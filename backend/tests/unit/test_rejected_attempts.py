"""An unusable model answer uses a repair attempt, and every attempt reports its end."""

from pathlib import Path

from orod.domain.errors import ModelConfigurationError, PatchRejectedError
from orod.domain.events import EventType
from orod.domain.models import FileEdit, PatchProposal, RunStatus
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


def edits(replace: str) -> PatchProposal:
    edit = FileEdit(path="app.py", search="bad", replace=replace)
    return GOOD.model_copy(update={"edits": [edit]})


async def test_a_refused_patch_sent_again_is_asked_for_differently(tmp_path: Path) -> None:
    models = ScriptedModels(main=[edits("a"), edits("a"), edits("b")])
    run = GraphRun(tmp_path, models)
    run.repository.validation_failures = 1

    record = await run.start()

    assert record.validation is not None and record.validation.passed
    assert "exactly the edits that were refused" in str(models.previous_errors[2])
    assert "exactly the edits that were refused" not in str(models.previous_errors[1])
    # Asking again belongs to the same attempt.
    assert len(await run.events("developer", EventType.AGENT_STARTED)) == 2


async def test_a_patch_sent_a_third_time_is_refused_without_validating_it(tmp_path: Path) -> None:
    models = ScriptedModels(main=[edits("a")] * 3)
    run = GraphRun(tmp_path, models, attempts=2)
    run.repository.validation_failures = 1

    record = await run.start()

    assert record.patch is None
    assert record.validation is not None
    assert "sent the refused patch again" in record.validation.summary
    assert models.calls == ["main"] * 3


async def test_an_unusable_edit_is_repaired_with_its_hint(tmp_path: Path) -> None:
    models = ScriptedModels(main=[edits("a"), edits("b")])
    run = GraphRun(tmp_path, models)
    run.repository.render_errors = [PatchRejectedError("edit 1 was not found", hint="copy: bad")]

    await run.start()

    assert "copy: bad" in str(models.previous_errors[1])
    messages = [item.model_dump_json() for item in await run.store.list_events("run-1")]
    assert not any("copy: bad" in item for item in messages)


async def test_the_fallback_answers_when_the_second_request_fails(tmp_path: Path) -> None:
    down = ModelConfigurationError("main: gone")
    models = ScriptedModels(main=[edits("a"), edits("a"), down], spare=[edits("b")])
    run = GraphRun(tmp_path, models)
    run.repository.validation_failures = 1

    record = await run.start()

    assert models.calls == ["main", "main", "main", "spare"]
    assert record.validation is not None and record.validation.passed


async def test_a_patch_that_passed_may_be_sent_again_after_a_review(tmp_path: Path) -> None:
    models = ScriptedModels(main=[edits("a"), edits("a")])
    run = GraphRun(tmp_path, models, approval=True)

    await run.start()
    record = await run.decide("regenerate", "keep it if it is right")

    assert models.calls == ["main", "main"]
    assert record.patch is not None


async def test_a_repeated_patch_keeps_the_original_reason(tmp_path: Path) -> None:
    models = ScriptedModels(main=[edits("a"), edits("a"), edits("a"), edits("b")])
    run = GraphRun(tmp_path, models)
    run.repository.validation_failures = 1

    record = await run.start()

    assert "F821" in str(models.previous_errors[3])
    assert record.validation is not None and record.validation.passed


async def test_an_outage_does_not_turn_a_passed_patch_into_a_refused_one(tmp_path: Path) -> None:
    gone = ModelConfigurationError("main: gone")
    models = ScriptedModels(main=[edits("a"), gone, edits("a")])
    run = GraphRun(tmp_path, models, approval=True)

    await run.start()
    await run.decide("regenerate", "keep it if it is right")
    record = await run.decide("retry")

    assert models.calls == ["main"] * 3
    assert record.patch is not None
