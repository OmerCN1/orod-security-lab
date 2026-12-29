"""An unusable model answer uses the repair attempt, and every attempt reports its end."""

from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver

from orod.adapters.persistence.sqlite import SQLiteRunStore
from orod.agents.base import AgentServices
from orod.application.run_analysis import RunCoordinator
from orod.config import Settings
from orod.domain.errors import PatchRejectedError
from orod.domain.events import EventType, RunEvent
from orod.domain.models import (
    AdvisorySyncResult,
    FileEntry,
    Finding,
    FindingSource,
    PatchProposal,
    RepositorySnapshot,
    RunRecord,
    RunStatus,
    Severity,
    ValidationResult,
)
from orod.graph.builder import build_security_team

GOOD = PatchProposal(
    unified_diff="--- a/app.py\n+++ b/app.py\n@@ -1 +1 @@\n-bad\n+good\n",
    changed_files=["app.py"],
    finding_ids=["b608"],
    explanation="Bound the parameter.",
)


class FakeRepository:
    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace
        self.patched = False

    async def prepare(self, *args: object) -> RepositorySnapshot:
        return RepositorySnapshot(
            repository_url="demo://fake",
            workspace_path=str(self.workspace),
            trusted=True,
            files=[FileEntry(path="app.py", size=4, language="python")],
        )

    async def read_files(self, snapshot: object, paths: list[str], **_: object) -> dict[str, str]:
        return {path: "bad\n" for path in paths}

    async def read_base_files(
        self, snapshot: object, paths: list[str], **_: object
    ) -> dict[str, str]:
        return {path: "bad\n" for path in paths}

    async def apply_patch(self, snapshot: object, patch: PatchProposal) -> str:
        self.patched = True
        return patch.unified_diff

    async def discover_dependencies(self, snapshot: object) -> list[object]:
        return []

    async def record_baseline(self, snapshot: object) -> None:
        return None

    async def validate(self, snapshot: object, baseline: object = None) -> ValidationResult:
        return ValidationResult(passed=True, summary="ok")


class FakeScanner:
    name = "fake"

    def __init__(self, repository: FakeRepository) -> None:
        self.repository = repository

    async def scan(self, snapshot: object) -> list[Finding]:
        if self.repository.patched:
            return []
        return [
            Finding(
                id="b608",
                source=FindingSource.BANDIT,
                rule_id="B608",
                severity=Severity.MEDIUM,
                title="B608",
                message="B608",
                file_path="app.py",
                line=1,
            )
        ]


class NoAdvisories:
    async def scan_dependencies(
        self, dependencies: object
    ) -> tuple[list[Finding], AdvisorySyncResult]:
        return [], AdvisorySyncResult(queried_packages=0, matched_advisories=0, cached_advisories=0)


class ScriptedProvider:
    """Plays one outcome per attempt: a patch, no patch, or a rejected answer."""

    def __init__(self, *outcomes: PatchProposal | PatchRejectedError | None) -> None:
        self.outcomes = list(outcomes)
        self.previous_errors: list[object] = []

    async def propose_patch(self, *args: Any) -> PatchProposal | None:
        self.previous_errors.append(args[3])
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, PatchRejectedError):
            raise outcome
        return outcome

    def for_model(self, model: str | None) -> "ScriptedProvider":
        return self


async def run_graph(tmp_path: Path, provider: ScriptedProvider) -> tuple[RunRecord, list[RunEvent]]:
    store = SQLiteRunStore(tmp_path / "orod.sqlite3")
    await store.initialize()
    repository = FakeRepository(tmp_path)
    services = AgentServices(
        settings=Settings(require_human_approval=False, enable_github_publish=False),
        store=store,  # type: ignore[arg-type]
        repository=repository,  # type: ignore[arg-type]
        scanners=[FakeScanner(repository)],
        vulnerabilities=NoAdvisories(),
        vector_store=None,  # type: ignore[arg-type]
        llm=provider,  # type: ignore[arg-type]
        llms=provider,  # type: ignore[arg-type]
        publisher=None,  # type: ignore[arg-type]
    )
    graph: Any = build_security_team(services, InMemorySaver())
    run = RunRecord(id="run-1", repository_url="demo://fake", trusted=True)
    await store.create_run(run)
    await graph.ainvoke(
        RunCoordinator._initial_state(run),  # noqa: SLF001
        config={"configurable": {"thread_id": run.id}},
    )
    record = await store.get_run(run.id)
    assert record is not None
    return record, await store.list_events(run.id)


def developer_events(events: list[RunEvent], kind: EventType) -> int:
    return sum(1 for item in events if item.agent == "developer" and item.event_type == kind)


async def test_an_unusable_answer_is_repaired_on_the_second_attempt(tmp_path: Path) -> None:
    provider = ScriptedProvider(PatchRejectedError("model answer was unusable"), GOOD)

    record, _ = await run_graph(tmp_path, provider)

    assert record.status == RunStatus.COMPLETED
    assert record.patch is not None
    assert record.validation is not None and record.validation.passed
    # The second attempt is told why the first one was discarded.
    assert "model answer was unusable" in str(provider.previous_errors[1])


async def test_two_unusable_answers_end_the_run_without_a_patch(tmp_path: Path) -> None:
    provider = ScriptedProvider(PatchRejectedError("unusable"), PatchRejectedError("unusable"))

    record, _ = await run_graph(tmp_path, provider)

    assert record.status == RunStatus.COMPLETED
    assert record.patch is None
    assert provider.outcomes == []


async def test_a_declined_patch_is_not_retried(tmp_path: Path) -> None:
    provider = ScriptedProvider(None)

    record, _ = await run_graph(tmp_path, provider)

    assert record.patch is None
    assert len(provider.previous_errors) == 1


async def test_a_rejected_attempt_completes_the_developer(tmp_path: Path) -> None:
    provider = ScriptedProvider(PatchRejectedError("unusable"), GOOD)

    _, events = await run_graph(tmp_path, provider)

    assert developer_events(events, EventType.AGENT_STARTED) == 2
    assert developer_events(events, EventType.AGENT_COMPLETED) == 2
