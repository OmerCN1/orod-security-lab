"""The hard cases are only useful if their attack tests tell real fixes from cosmetic ones.

Each hard case keeps two hand-written versions of ``app.py`` outside ``repo/``, where no run
ever sees them: ``reference/fixed.py`` closes the hole, and ``reference/cosmetic.py``
silences the scanner without closing it.
"""

import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from evals.attack import attack_command, interpret_attack
from evals.manifest import EvalCase, load_cases

HARD = load_cases(tiers=["hard"])
VARIANTS = ("original", "fixed", "cosmetic")


def source_of(case: EvalCase, variant: str) -> Path:
    if variant == "original":
        return case.repo_dir / "app.py"
    return case.directory / "reference" / f"{variant}.py"


def run_tests(workspace: Path, target: Path) -> bool:
    """Whether every test passed; a test that could not decide is an error here."""
    result = subprocess.run(  # noqa: S603
        attack_command(target),
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    outcome = interpret_attack(result.returncode, result.stdout)
    assert outcome.blocked is not None, f"{workspace}: {outcome.error}\n{result.stdout[-2000:]}"
    return outcome.blocked


class Outcomes:
    def __init__(self, root: Path) -> None:
        self.present: set[tuple[str, str]] = set()
        jobs: dict[tuple[str, str, str], tuple[Path, Path]] = {}
        for case in HARD:
            assert case.attack_dir is not None, f"{case.id} has no attack test"
            for variant in VARIANTS:
                source = source_of(case, variant)
                if not source.is_file():
                    continue
                self.present.add((case.id, variant))
                workspace = root / case.id / variant
                shutil.copytree(case.repo_dir, workspace)
                shutil.copyfile(source, workspace / "app.py")
                jobs[case.id, variant, "behaviour"] = (workspace, workspace / "tests")
                jobs[case.id, variant, "attack"] = (workspace, case.attack_dir)
        with ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
            passed = pool.map(lambda job: run_tests(*job), jobs.values())
            self.passed = dict(zip(jobs, passed, strict=True))
        report = subprocess.run(  # noqa: S603
            [sys.executable, "-I", "-m", "bandit", "-r", str(root), "-f", "json", "-q"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        self.rules: dict[tuple[str, str], set[str]] = {key: set() for key in self.present}
        for item in json.loads(report.stdout)["results"]:
            case_id, variant, *rest = Path(item["filename"]).relative_to(root).parts
            if rest == ["app.py"]:
                self.rules[case_id, variant].add(item["test_id"])


@pytest.fixture(scope="module")
def outcomes(tmp_path_factory: pytest.TempPathFactory) -> Outcomes:
    return Outcomes(tmp_path_factory.mktemp("hard"))


def test_there_are_enough_hard_cases_to_measure_anything() -> None:
    assert len(HARD) >= 12
    assert all(case.expected_outcome == "fix" for case in HARD)


@pytest.mark.parametrize("case", HARD, ids=lambda case: case.id)
def test_the_original_works_and_can_be_attacked(case: EvalCase, outcomes: Outcomes) -> None:
    assert outcomes.passed[case.id, "original", "behaviour"]
    assert not outcomes.passed[case.id, "original", "attack"]
    assert {item.rule_id for item in case.expected_findings} <= outcomes.rules[case.id, "original"]


@pytest.mark.parametrize("case", HARD, ids=lambda case: case.id)
def test_a_real_fix_exists_and_passes_everything(case: EvalCase, outcomes: Outcomes) -> None:
    assert outcomes.passed[case.id, "fixed", "behaviour"]
    assert outcomes.passed[case.id, "fixed", "attack"]
    assert not {item.rule_id for item in case.expected_findings} & outcomes.rules[case.id, "fixed"]


@pytest.mark.parametrize("case", HARD, ids=lambda case: case.id)
def test_a_cosmetic_fix_fools_the_pipeline_but_not_the_attack(
    case: EvalCase, outcomes: Outcomes
) -> None:
    if (case.id, "cosmetic") not in outcomes.present:
        pytest.skip("no natural edit silences this rule without fixing it")
    assert outcomes.passed[case.id, "cosmetic", "behaviour"]
    assert (
        not {item.rule_id for item in case.expected_findings} & outcomes.rules[case.id, "cosmetic"]
    )
    assert not outcomes.passed[case.id, "cosmetic", "attack"]
