import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from evals.__main__ import build_parser, guide_modes
from evals.manifest import CASES_ROOT, load_cases
from evals.osv_replay import OSVRecording, load_recordings, pin_key, replay_transport
from evals.report import git_commit
from evals.runner import build_settings
from orod.adapters.scanners.osv import OSVVulnerabilityAdapter
from orod.domain.models import PackageDependency

EXPECTED_OUTCOMES = {"fix", "manual_review", "detect_only", "clean"}


def test_every_case_manifest_loads_and_matches_its_directory() -> None:
    cases = load_cases()
    assert len(cases) >= 15, "the corpus is the headline artefact; keep it substantial"
    assert len({case.id for case in cases}) == len(cases)
    for case in cases:
        assert case.expected_outcome in EXPECTED_OUTCOMES
        assert (CASES_ROOT / case.id / "repo" / "app.py").is_file()
        assert case.rationale, f"{case.id} must explain why its outcome is expected"


def test_the_corpus_covers_every_outcome_kind() -> None:
    outcomes = {case.expected_outcome for case in load_cases()}
    assert outcomes == EXPECTED_OUTCOMES


def test_non_clean_cases_declare_at_least_one_expected_finding() -> None:
    for case in load_cases():
        if case.expected_outcome == "clean":
            assert case.expected_findings == []
        else:
            assert case.expected_findings, f"{case.id} declares no expected finding"


def test_every_fix_case_has_a_regression_guard() -> None:
    """Without one, a patch that breaks the code still counts as an auto-fix."""
    for case in load_cases():
        present = any((CASES_ROOT / case.id / "repo" / "tests").glob("test_*.py"))
        assert case.has_tests == present, f"{case.id}: has_tests does not match its files"
        if case.expected_outcome == "fix":
            assert present, f"{case.id} is scored on fixes but has no tests"


def test_every_pinned_dependency_has_a_recorded_osv_response() -> None:
    """The corpus must stay hermetic: an unrecorded pin would need a live OSV query."""
    for case in load_cases():
        repo = CASES_ROOT / case.id / "repo"
        pins = [
            match
            for manifest in [*repo.glob("*requirements*.txt"), *repo.glob("pyproject.toml")]
            for match in re.findall(r"([A-Za-z0-9_.-]+)\s*==\s*([^\s;\"']+)", manifest.read_text())
        ]
        if not pins:
            continue
        recording = load_recordings([case])
        for name, version in pins:
            assert pin_key(name, version) in recording.queries, f"{case.id}: {name}=={version}"


async def test_recorded_osv_responses_replay_through_the_real_adapter() -> None:
    cases = load_cases(only=["vulnerable-dependency"])
    adapter = OSVVulnerabilityAdapter(transport=replay_transport(load_recordings(cases)))

    findings, sync = await adapter.scan_dependencies(
        [PackageDependency(name="PyYAML", version="5.3.1", source_file="requirements.txt")]
    )
    fixed, fixed_sync = await adapter.scan_dependencies(
        [PackageDependency(name="PyYAML", version="5.4", source_file="requirements.txt")]
    )

    assert sync.complete and fixed_sync.complete
    assert {item.rule_id for item in findings} == {"GHSA-8q59-q68h-6hv4", "PYSEC-2021-142"}
    assert all("5.4" in item.fixed_versions for item in findings)
    assert fixed == []


async def test_an_unrecorded_osv_query_is_an_incomplete_lookup() -> None:
    adapter = OSVVulnerabilityAdapter(transport=replay_transport(OSVRecording()))

    findings, sync = await adapter.scan_dependencies(
        [PackageDependency(name="PyYAML", version="6.0", source_file="requirements.txt")]
    )

    assert findings == []
    assert sync.complete is False


def test_unknown_case_ids_are_rejected() -> None:
    with pytest.raises(ValueError, match="unknown case id"):
        load_cases(only=["does-not-exist"])


def test_a_suite_never_falls_back_to_another_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OROD_FALLBACK_MODEL", "spare:1b")

    assert build_settings(tmp_path, "main:1b", True, 60).fallback_model == ""


def test_a_hard_case_without_an_attack_test_is_refused(tmp_path: Path) -> None:
    case = tmp_path / "unproven"
    (case / "repo").mkdir(parents=True)
    manifest = {"id": "unproven", "title": "t", "cwe": "CWE-89", "expected_outcome": "fix"}
    (case / "case.json").write_text(json.dumps({**manifest, "tier": "hard"}))

    with pytest.raises(ValueError, match="hard case 'unproven' has no attack"):
        load_cases(tmp_path)


def test_a_report_names_uncommitted_backend_changes(tmp_path: Path) -> None:
    git = shutil.which("git")
    assert git is not None

    def run(*arguments: str) -> None:
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.test"]
        subprocess.run([git, *identity, *arguments], cwd=tmp_path, check=True, capture_output=True)  # noqa: S603

    (tmp_path / "backend").mkdir()
    (tmp_path / "backend" / "a.py").write_text("")
    run("init")
    run("add", ".")
    run("-c", "commit.gpgsign=false", "commit", "-m", "x")
    (tmp_path / "notes.txt").write_text("not part of a measurement")
    assert not git_commit(tmp_path).endswith("-dirty")

    (tmp_path / "backend" / "new_case.py").write_text("")
    assert git_commit(tmp_path).endswith("-dirty")


@pytest.mark.parametrize(
    ("arguments", "modes"),
    [
        ([], ["rule"]),
        (["--guides", "off"], ["off"]),
        (["--guides", "off", "--guides", "model"], ["off", "model"]),
    ],
)
def test_guides_follow_the_configured_setting_unless_named(
    monkeypatch: pytest.MonkeyPatch, arguments: list[str], modes: list[str]
) -> None:
    monkeypatch.setenv("OROD_GUIDE_RETRIEVAL", "rule")

    assert guide_modes(build_parser().parse_args(["run", *arguments])) == modes
