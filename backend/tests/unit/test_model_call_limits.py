"""Every model call is bounded, and an unusable answer is told apart from "no patch"."""

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest

from orod.adapters.llm.anthropic import AnthropicLLMProvider
from orod.adapters.llm.factory import build_primary_provider
from orod.adapters.llm.ollama import OllamaLLMProvider
from orod.adapters.llm.prompts import build_patch_prompt
from orod.config import Settings
from orod.domain.errors import ModelTimeoutError, PatchRejectedError
from orod.domain.models import (
    Finding,
    FindingSource,
    RepositorySnapshot,
    Severity,
)

SNAPSHOT = RepositorySnapshot(repository_url="demo://fake", workspace_path="workspaces/fake")
FINDING = Finding(
    id="f1",
    source=FindingSource.BANDIT,
    rule_id="B608",
    severity=Severity.MEDIUM,
    title="sql",
    message="sql",
    file_path="app.py",
    line=1,
)
SOURCES = {"app.py": "query = 'SELECT %s' % value\n"}


class StubModel:
    """Answers with a fixed envelope, optionally after a delay."""

    def __init__(self, envelope: dict[str, Any], delay: float = 0) -> None:
        self.envelope = envelope
        self.delay = delay

    def with_structured_output(self, *_: object, **__: object) -> "StubModel":
        return self

    async def ainvoke(self, messages: object) -> dict[str, Any]:
        await asyncio.sleep(self.delay)
        return self.envelope


def ollama(envelope: dict[str, Any], delay: float = 0, timeout: float = 5) -> OllamaLLMProvider:
    provider = OllamaLLMProvider("http://localhost:11434", "demo", timeout_seconds=timeout)
    provider._model = StubModel(envelope, delay)  # type: ignore[assignment]  # noqa: SLF001
    return provider


def test_the_configured_context_window_reaches_ollama() -> None:
    provider = build_primary_provider(Settings(chat_model="demo", ollama_num_ctx=12_288))

    assert isinstance(provider, OllamaLLMProvider)
    assert provider._model.num_ctx == 12_288  # noqa: SLF001


def test_the_configured_answer_length_reaches_ollama() -> None:
    provider = build_primary_provider(Settings(chat_model="demo", ollama_max_output_tokens=1_024))

    assert isinstance(provider, OllamaLLMProvider)
    assert provider._model.num_predict == 1_024  # noqa: SLF001


async def test_an_ollama_answer_that_hit_the_length_limit_says_so() -> None:
    """A model repeating itself must hear why its answer was useless before the repair."""
    raw = SimpleNamespace(
        usage_metadata={"input_tokens": 9, "output_tokens": 2_048},
        response_metadata={"done_reason": "length"},
    )
    provider = ollama({"parsed": None, "raw": raw})

    with pytest.raises(PatchRejectedError, match="cut off at the 2048-token limit"):
        await provider.propose_patch(SNAPSHOT, [FINDING], SOURCES)

    usage = provider.usage()
    assert (usage.failed_calls, usage.output_tokens) == (1, 2_048)


async def test_the_configured_timeout_stops_a_hung_ollama_call() -> None:
    provider = build_primary_provider(Settings(chat_model="demo", llm_timeout_seconds=1))
    assert isinstance(provider, OllamaLLMProvider)
    provider._model = StubModel({"parsed": None}, delay=30)  # type: ignore[assignment]  # noqa: SLF001

    with pytest.raises(ModelTimeoutError, match="demo did not answer within 1"):
        await asyncio.wait_for(provider.propose_patch(SNAPSHOT, [FINDING], SOURCES), timeout=5)

    assert provider.usage().failed_calls == 1


async def test_an_ollama_answer_outside_the_schema_is_a_rejected_patch() -> None:
    provider = ollama({"parsed": None, "raw": None, "parsing_error": ValueError("secret text")})

    with pytest.raises(PatchRejectedError, match="did not match the edit format") as caught:
        await provider.propose_patch(SNAPSHOT, [FINDING], SOURCES)

    # The answer can quote repository content, so it never reaches events or logs.
    assert "secret text" not in str(caught.value)
    assert provider.usage().failed_calls == 1


async def test_an_ollama_dict_with_missing_fields_is_a_rejected_patch() -> None:
    provider = ollama({"parsed": {"edits": "not a list"}, "raw": None})

    with pytest.raises(PatchRejectedError, match="did not match the edit format"):
        await provider.propose_patch(SNAPSHOT, [FINDING], SOURCES)


def anthropic_answering(stop_reason: str, *texts: str) -> AnthropicLLMProvider:
    async def create(**_: Any) -> SimpleNamespace:
        return SimpleNamespace(
            stop_reason=stop_reason,
            content=[SimpleNamespace(type="text", text=text) for text in texts],
            usage=SimpleNamespace(input_tokens=7, output_tokens=3),
        )

    provider = AnthropicLLMProvider(api_key="test", model="claude-sonnet-5")
    provider._client = SimpleNamespace(messages=SimpleNamespace(create=create))  # type: ignore[assignment]  # noqa: SLF001
    return provider


@pytest.mark.parametrize(
    ("stop_reason", "texts"),
    [
        ("max_tokens", ['{"edits": [{"path": "app']),
        ("end_turn", ['{"edits": 1}']),
        ("end_turn", []),
    ],
)
async def test_an_unusable_anthropic_answer_is_a_rejected_patch(
    stop_reason: str, texts: list[str]
) -> None:
    provider = anthropic_answering(stop_reason, *texts)

    with pytest.raises(PatchRejectedError, match="did not match the edit format"):
        await provider.propose_patch(SNAPSHOT, [FINDING], SOURCES)

    usage = provider.usage()
    assert (usage.calls, usage.failed_calls) == (1, 1)
    # The tokens were spent, so the cost report must still see them.
    assert usage.total_tokens == 10


@pytest.mark.parametrize("texts", [[], ["I can't help with that."]])
async def test_an_anthropic_refusal_is_no_patch_rather_than_a_retry(texts: list[str]) -> None:
    provider = anthropic_answering("refusal", *texts)

    assert await provider.propose_patch(SNAPSHOT, [FINDING], SOURCES) is None


def test_package_advisories_are_not_put_in_the_patch_prompt() -> None:
    # They describe the repository's packages, not the flagged line, and each can be
    # 20,000 characters long.
    related = FINDING.model_copy(update={"rag_context": ["GHSA-demo: unrelated package"]})

    prompt = build_patch_prompt(SNAPSHOT, [related], SOURCES)

    assert "B608" in prompt
    assert "GHSA-demo" not in prompt
