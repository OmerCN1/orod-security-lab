"""Fakes that let a test drive the real graph with scripted model behaviour."""

from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from orod.adapters.persistence.sqlite import SQLiteRunStore
from orod.agents.base import AgentServices
from orod.application.run_analysis import RunCoordinator
from orod.config import Settings
from orod.domain.events import EventType, RunEvent
from orod.domain.models import (
    AdvisorySyncResult,
    FileEntry,
    Finding,
    FindingSource,
    PatchProposal,
    RepositorySnapshot,
    RunRecord,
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
        self.validation_failures = 0
        self.render_errors: list[Exception] = []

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

    async def render_edits(
        self, snapshot: object, edits: object, allowed: object
    ) -> tuple[str, list[str]]:
        if self.render_errors:
            raise self.render_errors.pop(0)
        return GOOD.unified_diff, GOOD.changed_files

    async def apply_patch(self, snapshot: object, patch: PatchProposal) -> str:
        self.patched = True
        return patch.unified_diff

    async def revert_patch(self, snapshot: object, applied_diff: str) -> None:
        self.patched = False

    async def discover_dependencies(self, snapshot: object) -> list[object]:
        return []

    async def record_baseline(self, snapshot: object) -> None:
        return None

    async def validate(self, snapshot: object, baseline: object = None) -> ValidationResult:
        if self.validation_failures:
            self.validation_failures -= 1
            return ValidationResult(passed=False, summary="Validation failed: F821 app.py")
        return ValidationResult(passed=True, summary="ok")


class FakeScanner:
    name = "fake"

    def __init__(self, repository: FakeRepository) -> None:
        self.repository = repository
        self.scans = 0
        self.main = [
            Finding(
                id="b608",
                source=FindingSource.BANDIT,
                rule_id="B608",
                severity=Severity.MEDIUM,
                title="B608",
                message="B608",
                file_path="app.py",
                line=1,
            ),
        ]
        self.extra: list[Finding] = []

    async def scan(self, snapshot: object) -> list[Finding]:
        self.scans += 1
        if self.repository.patched:
            return []
        return [*self.main, *self.extra]


class NoAdvisories:
    async def scan_dependencies(
        self, dependencies: object
    ) -> tuple[list[Finding], AdvisorySyncResult]:
        return [], AdvisorySyncResult(queried_packages=0, matched_advisories=0, cached_advisories=0)


class ScriptedModels:
    """Registry and providers in one: each model plays its outcomes, one per call."""

    def __init__(self, **outcomes: list[PatchProposal | Exception | None]) -> None:
        self.outcomes = outcomes
        self.calls: list[str] = []
        self.previous_errors: list[object] = []
        self.findings: list[list[Finding]] = []

    def candidates(self, model: str | None) -> list[str]:
        names = list(self.outcomes)
        return names[names.index(model) :] if model else names

    def for_model(self, model: str) -> "ScriptedModel":
        return ScriptedModel(self, model)


class ScriptedModel:
    def __init__(self, models: ScriptedModels, name: str) -> None:
        self.models = models
        self.name = name

    async def propose_patch(self, *args: Any) -> PatchProposal | None:
        self.models.calls.append(self.name)
        self.models.previous_errors.append(args[3])
        self.models.findings.append(args[1])
        outcome = self.models.outcomes[self.name].pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome.model_copy(deep=True) if outcome is not None else None


class GraphRun:
    """One run of the real graph over fakes, which can be resumed after a review."""

    def __init__(
        self,
        tmp_path: Path,
        models: ScriptedModels,
        *,
        approval: bool = False,
        guides: Any = None,
        attempts: int = 3,
    ) -> None:
        self.store = SQLiteRunStore(tmp_path / "orod.sqlite3")
        self.repository = FakeRepository(tmp_path)
        self.scanner = FakeScanner(self.repository)
        services = AgentServices(
            settings=Settings(
                require_human_approval=approval,
                enable_github_publish=False,
                llm_retry_delay_seconds=0,
                max_patch_attempts=attempts,
            ),
            store=self.store,  # type: ignore[arg-type]
            repository=self.repository,  # type: ignore[arg-type]
            scanners=[self.scanner],
            vulnerabilities=NoAdvisories(),
            vector_store=None,  # type: ignore[arg-type]
            llm=None,  # type: ignore[arg-type]
            llms=models,  # type: ignore[arg-type]
            publisher=None,  # type: ignore[arg-type]
            guides=guides,
        )
        self.graph: Any = build_security_team(services, InMemorySaver())

    async def _invoke(self, payload: object) -> RunRecord:
        await self.graph.ainvoke(payload, config={"configurable": {"thread_id": "run-1"}})
        record = await self.store.get_run("run-1")
        assert record is not None
        return record

    async def start(self) -> RunRecord:
        await self.store.initialize()
        run = RunRecord(id="run-1", repository_url="demo://fake", trusted=True)
        await self.store.create_run(run)
        return await self._invoke(RunCoordinator._initial_state(run))  # noqa: SLF001

    async def decide(self, decision: str, feedback: str | None = None) -> RunRecord:
        return await self._invoke(Command(resume={"decision": decision, "feedback": feedback}))

    async def events(self, agent: str, kind: EventType | None = None) -> list[RunEvent]:
        return [
            item
            for item in await self.store.list_events("run-1")
            if item.agent == agent and kind in (None, item.event_type)
        ]
