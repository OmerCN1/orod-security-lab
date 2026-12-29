"""Finding guides with and without a model that picks the fitting one."""

import json
from collections.abc import Sequence
from types import SimpleNamespace
from typing import Any

import pytest

from orod.adapters.guides.library import load_guides
from orod.adapters.guides.ranking import MAX_QUERY_CODE_CHARS, describe_guide, flagged_code
from orod.adapters.guides.retriever import FixGuideRetriever
from orod.adapters.llm.factory import build_llm_provider
from orod.adapters.llm.prompts import guide_choice_schema, parse_guide_choice
from orod.config import Settings
from orod.domain.dependencies import import_name
from orod.domain.errors import ModelUnavailableError, PatchRejectedError
from orod.domain.models import FindingSource
from tests.unit.test_guide_retrieval import finding, guide
from tests.unit.test_model_call_limits import anthropic_answering, ollama

VALUES, ORDER = guide("bind-values"), guide("order-by")
OTHER = guide("markup", "B704", "CWE-79")
SOURCE = "def report(column):\n    return f'SELECT 1 ORDER BY {column}'\n"


class FakeChooser:
    def __init__(self, answer: str | None | Exception) -> None:
        self.answer = answer
        self.asked: list[tuple[str, Sequence[str]]] = []

    async def choose_guide(self, finding: str, options: dict[str, str]) -> str | None:
        self.asked.append((finding, list(options)))
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer


async def find(chooser: FakeChooser | None, rule: str = "B608") -> tuple[list[str], str | None]:
    retriever = FixGuideRetriever([VALUES, ORDER, OTHER])
    result = await retriever.find(finding(rule), SOURCE, 1, chooser)
    return [item.id for item in result.guides], result.degraded


async def test_the_model_picks_among_the_guides_of_the_rule() -> None:
    chooser = FakeChooser("order-by")

    assert await find(chooser) == (["order-by"], None)
    ((text, offered),) = chooser.asked
    assert "ORDER BY {column}" in text
    assert offered == ["bind-values", "order-by"]


async def test_the_model_can_say_that_no_guide_fits() -> None:
    assert await find(FakeChooser(None)) == ([], None)


async def test_a_rule_without_a_guide_is_not_worth_a_call() -> None:
    chooser = FakeChooser("order-by")

    assert await find(chooser, "B104") == ([], None)
    assert chooser.asked == []


async def test_without_a_model_the_rule_lookup_answers() -> None:
    assert await find(None) == (["bind-values"], None)


@pytest.mark.parametrize(
    "error", [ModelUnavailableError("demo: Ollama is not reachable"), PatchRejectedError("bad id")]
)
async def test_a_failing_model_leaves_the_rule_lookup(error: Exception) -> None:
    assert await find(FakeChooser(error)) == (["bind-values"], str(error))


def test_only_an_offered_id_is_accepted() -> None:
    options = {"bind-values": "..."}

    assert guide_choice_schema(options)["properties"] == {
        "guide": {"type": "string", "enum": ["bind-values", "none"]}
    }
    assert parse_guide_choice('{"guide": "bind-values"}', options) == "bind-values"
    assert parse_guide_choice({"guide": "none"}, options) is None
    for answer in ('{"guide": "another"}', "not json", None, {"guide": ["bind-values"]}):
        with pytest.raises(PatchRejectedError):
            parse_guide_choice(answer, options)


async def test_ollama_and_anthropic_answer_the_same_question() -> None:
    raw = SimpleNamespace(usage_metadata={"input_tokens": 5, "output_tokens": 2})
    local = ollama({"parsed": None, "raw": None})
    local._chooser = SimpleNamespace(  # type: ignore[assignment]  # noqa: SLF001
        with_structured_output=lambda *_, **__: SimpleNamespace(ainvoke=answer(raw))
    )
    hosted = anthropic_answering("end_turn", json.dumps({"guide": "order-by"}))

    for provider in (local, hosted):
        assert await provider.choose_guide("finding", {"order-by": "text"}) == "order-by"
        assert provider.usage().calls == 1
        assert provider.usage().total_tokens > 0


def answer(raw: object) -> Any:
    async def ainvoke(_: object) -> dict[str, object]:
        return {"parsed": {"guide": "order-by"}, "raw": raw}

    return ainvoke


async def test_without_a_model_the_routing_provider_picks_nothing() -> None:
    provider = build_llm_provider(Settings(use_llm=False))

    assert await provider.choose_guide("finding", {"order-by": "text"}) is None


def test_the_query_shows_the_innermost_function_and_the_guide_hides_its_fix() -> None:
    source = "a = 1\n\ndef outer():\n    x = 1\n    def inner():\n        q = 'S'\n        run(q)\n"

    assert flagged_code(source, 7).splitlines()[0].strip() == "def inner():"
    assert "a = 1" in flagged_code(source, 1)
    text = describe_guide(VALUES.model_copy(update={"body": "When: a\nFix: b"}))
    assert "When: a" in text and "Fix:" not in text


def test_a_long_function_is_cut_around_the_flagged_line() -> None:
    filler = [f"    step_{number} = prepare({number})" for number in range(200)]
    lines = ["def long(value):", *filler[:150], "    return eval(value)", *filler[150:]]

    excerpt = flagged_code("\n".join(lines), 152)

    assert "return eval(value)" in excerpt
    assert "step_149 = " in excerpt
    assert len(excerpt) <= MAX_QUERY_CODE_CHARS


async def test_every_guide_for_a_weakness_is_offered_to_the_model() -> None:
    """Semgrep rules are unknown to the library, so its findings match a whole CWE."""
    guides = load_guides()
    for cwe in sorted({value for item in guides for value in item.cwe_ids}):
        chooser = FakeChooser(None)
        semgrep = finding("python.lang.rule", FindingSource.SEMGREP, cwe_ids=[f"{cwe}: Improper"])
        await FixGuideRetriever(guides).find(semgrep, "import subprocess\n", 1, chooser)

        ((_, offered),) = chooser.asked
        assert set(offered) == {item.id for item in guides if cwe in item.cwe_ids}


async def offered(available: set[str] | None) -> list[str]:
    needs = guide("needs-argon2", library="argon2")
    both = guide("needs-both", library="torch").model_copy(
        update={"libraries": ["safetensors", "torch"]}
    )
    chooser = FakeChooser(None)
    retriever = FixGuideRetriever([needs, both, guide("standard")])
    await retriever.find(finding(), SOURCE, 1, chooser, available)
    ((_, ids),) = chooser.asked
    return sorted(ids)


async def test_a_guide_for_a_library_the_repository_lacks_is_not_offered() -> None:
    """The model may not add dependencies, so such a guide leads to a patch that cannot run."""
    assert await offered(set()) == ["standard"]
    assert await offered({"torch"}) == ["standard"]
    assert await offered({"argon2", "torch", "safetensors"}) == [
        "needs-argon2",
        "needs-both",
        "standard",
    ]
    assert len(await offered(None)) == 3


@pytest.mark.parametrize(
    ("package", "name"),
    [("Argon2_CFFI", "argon2"), ("PyYAML", "yaml"), ("SQLAlchemy", "sqlalchemy"), ("a-b", "a_b")],
)
def test_a_package_is_known_by_its_import_name(package: str, name: str) -> None:
    assert import_name(package) == name
