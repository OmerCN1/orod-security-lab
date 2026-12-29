"""What a run does when its model is not there: retry, fall back, or stop and offer a retry."""

from pathlib import Path

from orod.domain.errors import ModelConfigurationError, ModelUnavailableError
from orod.domain.events import EventType
from orod.domain.models import RunStatus
from tests.graph_harness import GOOD, GraphRun, ScriptedModels

DOWN = ModelUnavailableError("main: Ollama is not reachable")
MISSING = ModelConfigurationError("main: the model is not pulled in Ollama")


def recovery(events: list[object]) -> list[object]:
    return [item.payload["recovery"] for item in events if "recovery" in item.payload]  # type: ignore[attr-defined]


async def test_a_short_outage_is_reported_and_survived(tmp_path: Path) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[DOWN, GOOD]))

    record = await run.start()

    assert record.patch is not None and record.patch.author == "main"
    [event] = [item for item in await run.events("developer") if "recovery" in item.payload]
    assert event.payload["recovery"] == "retry"
    assert event.payload["model"] == "main"
    assert (event.payload["call"], event.payload["max_calls"]) == (2, 3)
    assert event.payload["reason"] == "main: Ollama is not reachable"


async def test_the_fallback_model_finishes_the_run_and_is_named(tmp_path: Path) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[MISSING], spare=[GOOD]))

    record = await run.start()

    assert record.status == RunStatus.COMPLETED
    assert record.validation is not None and record.validation.passed
    assert record.patch is not None and record.patch.author == "spare"
    assert recovery(await run.events("developer")) == ["fallback"]  # type: ignore[arg-type]
    [patch_event] = await run.events("developer", EventType.PATCH)
    assert patch_event.payload["author"] == "spare"


async def test_a_repair_stays_with_the_model_that_answered(tmp_path: Path) -> None:
    models = ScriptedModels(main=[MISSING], spare=[GOOD, GOOD])
    run = GraphRun(tmp_path, models)
    run.repository.validation_failures = 1

    record = await run.start()

    assert record.validation is not None and record.validation.passed
    assert models.calls == ["main", "spare", "spare"]


async def test_without_any_model_a_headless_run_ends_and_keeps_its_findings(
    tmp_path: Path,
) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[DOWN] * 3))

    record = await run.start()

    assert record.status == RunStatus.COMPLETED
    assert record.model_error == "main: Ollama is not reachable"
    assert [item.rule_id for item in record.findings] == ["B608"]
    assert record.patch is None
    # There was nothing to validate, so no failed validation is claimed.
    assert record.validation is None
    assert await run.events("validator") == []
    started = await run.events("developer", EventType.AGENT_STARTED)
    completed = await run.events("developer", EventType.AGENT_COMPLETED)
    assert len(started) == len(completed) == 1
    assert completed[0].payload["recovery"] == "unavailable"


async def test_the_operator_can_retry_without_a_new_scan(tmp_path: Path) -> None:
    models = ScriptedModels(main=[DOWN] * 3 + [GOOD])
    run = GraphRun(tmp_path, models, approval=True)

    paused = await run.start()

    assert paused.status == RunStatus.AWAITING_REVIEW
    assert paused.review is not None
    assert paused.review.can_retry is True
    assert paused.review.can_approve is False
    assert paused.review.validation_summary == "main: Ollama is not reachable"
    assert run.scanner.scans == 1

    retried = await run.decide("retry")

    assert retried.status == RunStatus.AWAITING_REVIEW
    assert retried.review is not None
    assert (retried.review.can_approve, retried.review.can_retry) == (True, False)
    assert retried.model_error is None
    # The outage is not something the model did wrong, so it is not told to repair it.
    assert models.previous_errors[-1] is None
    # One more scan: the post-patch rescan of the validator.
    assert run.scanner.scans == 2

    done = await run.decide("approve")
    assert done.metrics is not None
    # The outage neither used up the repair budget nor counts as a human revision.
    assert (done.metrics.repair_attempts, done.metrics.human_revisions) == (1, 0)


async def test_a_retry_asks_the_first_model_again(tmp_path: Path) -> None:
    models = ScriptedModels(main=[MISSING, GOOD], spare=[ModelConfigurationError("spare: gone")])
    run = GraphRun(tmp_path, models, approval=True)

    await run.start()
    record = await run.decide("retry")

    assert models.calls == ["main", "spare", "main"]
    assert record.patch is not None and record.patch.author == "main"


async def test_an_outage_during_a_repair_leaves_no_stale_patch_or_verdict(tmp_path: Path) -> None:
    run = GraphRun(tmp_path, ScriptedModels(main=[GOOD, MISSING]), approval=True)
    run.repository.validation_failures = 1

    record = await run.start()

    assert record.patch is None
    assert record.validation is None
    assert run.repository.patched is False
    assert record.review is not None and record.review.can_retry


async def test_a_retry_after_a_failed_repair_still_knows_what_went_wrong(tmp_path: Path) -> None:
    models = ScriptedModels(main=[GOOD, MISSING, MISSING, GOOD])
    run = GraphRun(tmp_path, models, approval=True)
    run.repository.validation_failures = 1

    await run.start()
    await run.decide("retry")
    record = await run.decide("retry")

    assert record.patch is not None
    assert "F821 app.py" in str(models.previous_errors[-1])
    assert "+good" in str(models.previous_errors[-1])


async def test_retry_is_refused_when_no_model_was_missing(tmp_path: Path) -> None:
    models = ScriptedModels(main=[GOOD])
    run = GraphRun(tmp_path, models, approval=True)
    await run.start()

    record = await run.decide("retry")

    assert record.status == RunStatus.COMPLETED
    assert record.metrics is not None and record.metrics.review_decision == "reject"
    assert models.calls == ["main"]
