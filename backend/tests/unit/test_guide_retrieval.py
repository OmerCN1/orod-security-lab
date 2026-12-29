"""Guides reach the model for the findings it is asked to fix, and only then."""

from pathlib import Path

import pytest

from orod.adapters.execution.subprocess import SafeCommandRunner
from orod.adapters.guides.ranking import by_library, guides_for
from orod.adapters.llm.prompts import MAX_PROMPT_GUIDES, build_patch_prompt
from orod.adapters.repository.git import GitRepositoryAdapter
from orod.config import Settings
from orod.domain.events import EventLevel, EventType
from orod.domain.guides import FixGuide, GuideSearch
from orod.domain.models import (
    FileEntry,
    Finding,
    FindingSource,
    RepositorySnapshot,
    Severity,
)
from tests.graph_harness import GOOD, GraphRun, ScriptedModels

SNAPSHOT = RepositorySnapshot(repository_url="demo://fake", workspace_path="workspaces/fake")


def guide(identifier: str, rule: str = "B608", cwe: str = "CWE-89", library: str = "") -> FixGuide:
    return FixGuide(
        id=identifier,
        title=f"Title of {identifier}",
        cwe_ids=[cwe],
        rule_ids=[rule],
        libraries=[library] if library else [],
        sources=["https://docs.example.org"],
        body=f"When: {identifier}",
    )


def finding(
    rule: str = "B608", source: FindingSource = FindingSource.BANDIT, **extra: object
) -> Finding:
    values: dict[str, object] = {
        "id": f"id-{rule}",
        "source": source,
        "rule_id": rule,
        "severity": Severity.MEDIUM,
        "title": rule,
        "message": rule,
        "file_path": "app.py",
        "line": 1,
        **extra,
    }
    return Finding.model_validate(values)


def test_the_rule_decides_before_the_weakness() -> None:
    # Bandit files both eval and shell commands under CWE-78.
    shell, evaluated = guide("shell", "B602", "CWE-78"), guide("eval", "B307", "CWE-78")

    assert guides_for(finding("B307", cwe_ids=["CWE-78"]), [shell, evaluated]) == [evaluated]
    assert guides_for(finding("B999", cwe_ids=["CWE-78"]), [shell, evaluated]) == []


def test_a_semgrep_finding_is_matched_by_its_weakness() -> None:
    semgrep = finding(
        "python.lang.sqli", FindingSource.SEMGREP, cwe_ids=["CWE-89: Improper Neutralization"]
    )

    assert guides_for(semgrep, [guide("sql"), guide("xss", "B704", "CWE-79")]) == [guide("sql")]


def test_guides_for_an_imported_library_come_first() -> None:
    general, alchemy, django = (
        guide("general"),
        guide("alchemy", library="sqlalchemy"),
        guide("django", library="django"),
    )

    ordered = by_library([django, general, alchemy], "from sqlalchemy import text\n")

    assert ordered == [alchemy, general, django]


def test_guides_are_in_the_prompt_once_and_bounded() -> None:
    shared = guide("shared")
    first = finding("B608", guides=[shared, guide("second")])
    others = [finding(f"B70{n}", guides=[shared, guide(f"more-{n}")]) for n in range(6)]

    prompt = build_patch_prompt(SNAPSHOT, [first, *others], {"app.py": "x = 1\n"})

    assert prompt.count("When: shared") == 1
    assert prompt.count("<fix_guide ") == MAX_PROMPT_GUIDES
    assert prompt.index("When: shared") < prompt.index("<untrusted_repository_file")


def test_without_guides_the_prompt_does_not_mention_them() -> None:
    assert "fix_guide" not in build_patch_prompt(SNAPSHOT, [finding()], {"app.py": "x = 1\n"})


class FakeGuides:
    def __init__(self, outcome: GuideSearch | Exception) -> None:
        self.outcome = outcome
        self.asked: list[tuple[str, str]] = []
        self.choosers: list[object] = []

    async def find(
        self,
        item: Finding,
        source: str,
        limit: int,
        chooser: object = None,
        available: object = None,
    ) -> GuideSearch:
        self.available = available
        self.asked.append((item.rule_id, source))
        self.choosers.append(chooser)
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


async def test_a_selected_finding_carries_its_guides_to_the_model(tmp_path: Path) -> None:
    models = ScriptedModels(main=[GOOD])
    guides = FakeGuides(GuideSearch(guides=[guide("sql")]))
    run = GraphRun(tmp_path, models, guides=guides)

    record = await run.start()

    assert guides.asked == [("B608", "bad\n")]
    assert guides.choosers != [None], "the run's own model picks the guide"
    assert [item.id for item in record.findings[0].guides] == ["sql"]
    assert [item.id for item in models.findings[0][0].guides] == ["sql"]
    (event,) = [
        item for item in await run.events("security", EventType.RUN) if "guides" in item.payload
    ]
    assert event.payload["guides"] == {"b608": ["sql"]}
    assert event.level == EventLevel.INFO


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (RuntimeError("secret detail"), "RuntimeError"),
        (GuideSearch(guides=[guide("sql")], degraded="embedding model unavailable"), "embedding"),
    ],
)
async def test_a_failing_search_is_visible_and_does_not_stop_the_run(
    tmp_path: Path, outcome: GuideSearch | Exception, expected: str
) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[GOOD]), guides=FakeGuides(outcome))

    record = await run.start()

    assert record.patch is not None
    (event,) = [
        item for item in await run.events("security", EventType.RUN) if "guides" in item.payload
    ]
    assert event.level == EventLevel.WARNING
    assert expected in event.message
    assert "secret detail" not in event.message


async def test_a_model_that_failed_once_is_not_asked_for_every_finding(tmp_path: Path) -> None:
    guides = FakeGuides(GuideSearch(guides=[guide("sql")], degraded="main: no answer"))
    run = GraphRun(tmp_path, ScriptedModels(main=[GOOD]), guides=guides)
    run.scanner.extra = [finding("B602"), finding("B307")]

    await run.start()

    assert [chooser is None for chooser in guides.choosers] == [False, True, True]


async def test_the_guide_search_sees_every_flagged_file_whole(tmp_path: Path) -> None:
    """The prompt budget of ``read_files`` is shared by all files, so it must not apply here."""
    root = tmp_path / "workspaces" / "run"
    root.mkdir(parents=True)
    for name in ("first.py", "second.py"):
        (root / name).write_text("x = 1\n" * 10_000 + f"flagged = '{name}'\n")
    guides = FakeGuides(GuideSearch(guides=[guide("sql")]))
    run = GraphRun(tmp_path, ScriptedModels(main=[GOOD]), guides=guides)
    settings = Settings(workspace_root=tmp_path / "workspaces")
    real = GitRepositoryAdapter(settings, SafeCommandRunner({"git"}, settings.workspace_root))
    run.repository.workspace = root
    run.repository.read_files = real.read_files  # type: ignore[method-assign]
    run.scanner.extra = [
        finding("B602", file_path="missing.py"),
        finding("B307", file_path="first.py"),
        finding("B324", file_path="second.py"),
    ]
    run.scanner.main = []

    record = await run.start()

    seen = {rule: source.splitlines()[-1] for rule, source in guides.asked}
    assert seen == {"B307": "flagged = 'first.py'", "B324": "flagged = 'second.py'"}
    assert record is not None
    (event,) = [
        item for item in await run.events("security", EventType.RUN) if "guides" in item.payload
    ]
    assert event.level == EventLevel.WARNING


async def test_libraries_come_from_manifests_and_from_every_file(tmp_path: Path) -> None:
    root = tmp_path / "workspaces" / "run"
    root.mkdir(parents=True)
    (root / "app.py").write_text("import hashlib\n")
    (root / "other.py").write_text("from defusedxml import ElementTree\n")
    (root / "broken.py").write_text("def (:\n")
    (root / "requirements.txt").write_text("argon2-cffi==23.1.0\nPyYAML>=6\n")
    settings = Settings(workspace_root=tmp_path / "workspaces")
    real = GitRepositoryAdapter(settings, SafeCommandRunner({"git"}, settings.workspace_root))
    guides = FakeGuides(GuideSearch())
    run = GraphRun(tmp_path, ScriptedModels(main=[None]), guides=guides)
    names = ["app.py", "other.py", "broken.py", "gone.py"]
    snapshot = RepositorySnapshot(
        repository_url="demo://fake",
        workspace_path=str(root),
        trusted=True,
        files=[FileEntry(path=name, size=1, language="python") for name in names],
    )
    snapshot.dependencies = await real.discover_dependencies(snapshot)

    async def prepare(*_: object) -> RepositorySnapshot:
        return snapshot

    run.repository.prepare = prepare  # type: ignore[method-assign]
    run.repository.read_files = real.read_files  # type: ignore[method-assign]

    await run.start()

    assert guides.available == {"argon2", "yaml", "hashlib", "defusedxml"}


@pytest.mark.parametrize("limit", [1, 5])
async def test_the_configured_number_of_attempts_is_used(tmp_path: Path, limit: int) -> None:
    models = ScriptedModels(main=[GOOD] * 6)
    run = GraphRun(tmp_path, models, attempts=limit)
    run.repository.validation_failures = 6

    record = await run.start()

    assert record.validation is not None and not record.validation.passed
    assert len(models.calls) == limit
