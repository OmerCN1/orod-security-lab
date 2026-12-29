"""An unusable model answer uses a repair attempt, and every attempt reports its end."""

from pathlib import Path

from orod.domain.errors import PatchRejectedError
from orod.domain.events import EventType
from orod.domain.models import RunStatus
from tests.graph_harness import GOOD, GraphRun, ScriptedModels


async def test_an_unusable_answer_is_repaired_on_the_second_attempt(tmp_path: Path) -> None:
    models = ScriptedModels(main=[PatchRejectedError("model answer was unusable"), GOOD])

    record = await GraphRun(tmp_path, models).start()

    assert record.status == RunStatus.COMPLETED
    assert record.patch is not None
    assert record.validation is not None and record.validation.passed
    # The second attempt is told why the first one was discarded.
    assert "model answer was unusable" in str(models.previous_errors[1])


async def test_the_attempt_limit_ends_the_run_without_a_patch(tmp_path: Path) -> None:
    models = ScriptedModels(main=[PatchRejectedError("unusable") for _ in range(4)])

    record = await GraphRun(tmp_path, models).start()

    assert record.status == RunStatus.COMPLETED
    assert record.patch is None
    assert models.calls == ["main"] * 3


async def test_a_second_repair_can_still_succeed(tmp_path: Path) -> None:
    models = ScriptedModels(main=[PatchRejectedError("unusable"), GOOD, GOOD])
    run = GraphRun(tmp_path, models)
    run.repository.validation_failures = 1

    record = await run.start()

    assert record.validation is not None and record.validation.passed
    assert models.calls == ["main"] * 3
    # Only the latest attempt is described: it is the one the model has to improve on.
    assert "F821" in str(models.previous_errors[2])
    assert "unusable" not in str(models.previous_errors[2])


async def test_declining_after_an_unusable_answer_is_final(tmp_path: Path) -> None:
    models = ScriptedModels(main=[PatchRejectedError("unusable"), None, GOOD])

    record = await GraphRun(tmp_path, models).start()

    assert record.patch is None
    assert models.calls == ["main", "main"]


async def test_a_declined_patch_is_not_retried(tmp_path: Path) -> None:
    models = ScriptedModels(main=[None])

    record = await GraphRun(tmp_path, models).start()

    assert record.patch is None
    assert models.calls == ["main"]


async def test_a_rejected_attempt_completes_the_developer(tmp_path: Path) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[PatchRejectedError("unusable"), GOOD]))

    await run.start()

    assert len(await run.events("developer", EventType.AGENT_STARTED)) == 2
    assert len(await run.events("developer", EventType.AGENT_COMPLETED)) == 2
