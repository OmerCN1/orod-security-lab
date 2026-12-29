from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

CASES_ROOT = Path(__file__).parent / "cases"

ExpectedOutcome = Literal["fix", "manual_review", "detect_only", "clean"]
# ``hard`` cases need knowledge of the library to fix, and are scored with an attack test.
Tier = Literal["basic", "hard"]


class ExpectedFinding(BaseModel):
    """One finding the corpus asserts the security agent must report."""

    rule_id: str
    file_path: str | None = None
    severity: str | None = None

    def key(self) -> tuple[str, str | None]:
        return (self.rule_id, self.file_path)


class EvalCase(BaseModel):
    """A single controlled repository plus the outcome the pipeline owes it.

    ``expected_outcome`` separates what the pipeline is asked to do from what it is
    merely asked to see:

    ``fix``            a validated patch is required
    ``manual_review``  policy must decline to patch and hand the finding to a human
    ``detect_only``    detection is scored, remediation is not (no safe stdlib fix)
    ``clean``          a negative control - any finding is a false positive
    """

    id: str
    title: str
    cwe: str
    expected_outcome: ExpectedOutcome
    tier: Tier = "basic"
    expected_findings: list[ExpectedFinding] = Field(default_factory=list)
    allowed_extra_rules: list[str] = Field(default_factory=list)
    has_tests: bool = False
    tags: list[str] = Field(default_factory=list)
    rationale: str = ""

    # Where the case was loaded from; not part of the manifest.
    directory: Path = Field(default=CASES_ROOT, exclude=True)

    @property
    def repo_dir(self) -> Path:
        return self.directory / "repo"

    @property
    def attack_dir(self) -> Path | None:
        """The hidden attack tests. They sit beside ``repo/``, so no run ever reads them."""
        path = self.directory / "attack"
        return path if path.is_dir() else None

    @property
    def repository_url(self) -> str:
        return f"demo://{self.id}"

    @property
    def tolerated_rules(self) -> set[str]:
        return {item.rule_id for item in self.expected_findings} | set(self.allowed_extra_rules)


def load_cases(
    root: Path = CASES_ROOT,
    only: Iterable[str] | None = None,
    tiers: Iterable[Tier] | None = None,
) -> list[EvalCase]:
    """Load every case manifest, optionally filtered to explicit ids or tiers."""
    wanted = set(only) if only else None
    wanted_tiers = set(tiers) if tiers else None
    cases: list[EvalCase] = []
    for manifest_path in sorted(root.glob("*/case.json")):
        case = EvalCase.model_validate(json.loads(manifest_path.read_text()))
        if case.id != manifest_path.parent.name:
            raise ValueError(
                f"case id {case.id!r} does not match directory {manifest_path.parent.name!r}"
            )
        if not (manifest_path.parent / "repo").is_dir():
            raise ValueError(f"case {case.id!r} has no repo/ directory")
        case.directory = manifest_path.parent
        if case.tier == "hard" and case.attack_dir is None:
            raise ValueError(f"hard case {case.id!r} has no attack/ directory")
        if wanted_tiers is not None and case.tier not in wanted_tiers:
            continue
        if wanted is None or case.id in wanted:
            cases.append(case)
    if wanted:
        missing = wanted - {case.id for case in cases}
        if missing:
            raise ValueError(f"unknown case id(s): {', '.join(sorted(missing))}")
    return cases
