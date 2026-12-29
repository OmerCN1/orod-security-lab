"""Run a case's hidden attack test and decide what its result proves."""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PROBLEM = re.compile(r"^(?P<kind>FAILED|ERROR) (?P<node>\S+)", re.MULTILINE)
# The last line when every collected test ran and passed: nothing skipped, nothing xfailed.
ALL_PASSED = re.compile(r"^\d+ passed(?:, \d+ warnings?)? in ")


@dataclass(frozen=True, slots=True)
class AttackResult:
    # None when the test could not decide; ``error`` then says why.
    blocked: bool | None = None
    failures: list[str] = field(default_factory=list)
    error: str | None = None


def attack_command(attack_dir: Path) -> list[str]:
    """The fixed argv; run it with the patched repository as working directory."""
    return [
        *(sys.executable, "-B", "-m", "pytest", "-q", "-rfE", "-p", "no:cacheprovider"),
        # Not OROD's own pytest settings, which the location would otherwise select.
        *("-c", os.devnull, "--rootdir", str(attack_dir), str(attack_dir)),
    ]


def interpret_attack(return_code: int, stdout: str) -> AttackResult:
    """Only a run in which every test passed counts as blocked.

    A test that never got to its body - a broken import or fixture, a skip, a process that
    ended early - decides nothing, and must not be credited to the patch.
    """
    problems = [(item["kind"], item["node"]) for item in PROBLEM.finditer(stdout)]
    errors = [node for kind, node in problems if kind == "ERROR"]
    if errors:
        return AttackResult(error="error in " + ", ".join(errors))
    if return_code == 1 and problems:
        # Without the parameters, which hold the attack strings themselves.
        names = [node.split("::")[-1].split("[")[0] for _, node in problems]
        return AttackResult(blocked=False, failures=list(dict.fromkeys(names)))
    last_line = stdout.strip().splitlines()[-1] if stdout.strip() else ""
    if return_code == 0 and ALL_PASSED.match(last_line):
        return AttackResult(blocked=True)
    return AttackResult(error=f"exit code {return_code}, {last_line[:100] or 'no output'}")
