"""The harness runs the hidden attack test after a run, against what the run left behind."""

from pathlib import Path
from typing import Any

import pytest

from evals import runner
from evals.manifest import EvalCase, load_cases
from evals.metrics import CaseResult
from orod.adapters.llm.factory import CachingLLMProviderRegistry
from orod.adapters.scanners.osv import OSVVulnerabilityAdapter
from orod.domain.models import FileEdit, Finding, PatchProposal

[CASE] = load_cases(only=["password-hash-md5"])


class ScriptedModel:
    """Answers with one of the case's hand-written versions of the whole file."""

    def __init__(self, replacement: str) -> None:
        self.replacement = replacement
        self.seen: list[object] = []

    async def propose_patch(
        self, snapshot: Any, findings: list[Finding], sources: dict[str, str], *rest: object
    ) -> PatchProposal:
        self.seen.append((snapshot, findings, sources, *rest))
        return PatchProposal(
            unified_diff="",
            changed_files=["app.py"],
            finding_ids=[item.id for item in findings],
            explanation="scripted",
            edits=[FileEdit(path="app.py", search=sources["app.py"], replace=self.replacement)],
        )


async def run_with(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: EvalCase, variant: str
) -> tuple[CaseResult, ScriptedModel]:
    model = ScriptedModel((case.directory / "reference" / f"{variant}.py").read_text())
    monkeypatch.setattr(CachingLLMProviderRegistry, "for_model", lambda *_: model)
    settings = runner.build_settings(tmp_path, "scripted", True, 60)
    async with runner.running_app(settings, OSVVulnerabilityAdapter()) as app:
        return await runner.run_case(app, case, 60), model


async def test_a_real_fix_blocks_the_attack(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, _ = await run_with(tmp_path, monkeypatch, CASE, "fixed")

    assert result.outcome_met, result.outcome_detail
    assert result.attack_blocked is True


async def test_a_cosmetic_fix_is_exposed_and_the_run_never_hears_of_the_attack(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, model = await run_with(tmp_path, monkeypatch, CASE, "cosmetic")

    assert result.validation_passed
    assert result.attack_blocked is False
    assert not result.outcome_met
    assert "test_equal_passwords_do_not_share_a_hash" in result.outcome_detail
    # The pipeline accepted it, so there was no repair, and nothing it was given names the
    # attack: a leak would let the model write to the test.
    assert len(model.seen) == 1
    assert "attack" not in str(model.seen).lower()


@pytest.mark.parametrize(
    "source",
    [
        "import does_not_exist\n",
        "import pytest\n\n@pytest.fixture\ndef broken():\n    raise OSError\n\n"
        "def test_attack(broken):\n    pass\n",
        "# no tests here\n",
        "import pytest\n\ndef test_a():\n    pass\n\ndef test_b():\n    pytest.skip()\n",
        "import pytest\n\n@pytest.mark.xfail\ndef test_a():\n    assert False\n",
        "import os\n\ndef test_a():\n    os._exit(0)\n",
    ],
    ids=["import", "fixture", "empty", "skipped", "xfailed", "exits"],
)
async def test_an_attack_test_that_breaks_proves_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    attack = tmp_path / "attack"
    attack.mkdir()
    (attack / "test_attack.py").write_text(source)
    monkeypatch.setattr(EvalCase, "attack_dir", property(lambda self: attack), raising=True)

    result, _ = await run_with(tmp_path, monkeypatch, CASE, "fixed")

    assert result.attack_blocked is None
    assert not result.outcome_met
    assert "attack test could not run" in result.outcome_detail
