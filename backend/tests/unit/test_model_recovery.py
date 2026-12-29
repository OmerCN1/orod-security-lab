"""A model call is repeated while that can help, then handed to the fallback model."""

import asyncio
from collections.abc import Callable

import pytest

from orod.adapters.llm.factory import CachingLLMProviderRegistry
from orod.application.model_recovery import ModelSwitch, RetryPolicy, ask_with_recovery
from orod.config import Settings
from orod.domain.errors import (
    ModelConfigurationError,
    ModelError,
    ModelTimeoutError,
    ModelUnavailableError,
    PatchRejectedError,
)

POLICY = RetryPolicy(max_calls=3, base_delay_seconds=1, window_seconds=60)
DOWN = ModelUnavailableError("main: down")


class Models:
    """Plays scripted outcomes per model and keeps its own clock."""

    def __init__(self, **outcomes: list[object]) -> None:
        self.outcomes = outcomes
        self.calls: list[str] = []
        self.delays: list[float] = []
        self.switches: list[ModelSwitch] = []
        self.notified = asyncio.Event()
        self.now = 0.0
        self.seconds_per_call = 0.0

    async def call(self, model: str) -> object:
        self.calls.append(model)
        self.now += self.seconds_per_call
        outcome = self.outcomes[model].pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    async def notify(self, switch: ModelSwitch) -> None:
        self.switches.append(switch)
        self.notified.set()

    async def sleep(self, seconds: float) -> None:
        self.delays.append(seconds)
        self.now += seconds

    async def ask(self, *models: str, policy: RetryPolicy = POLICY) -> tuple[object, str]:
        return await ask_with_recovery(
            list(models),
            self.call,
            self.notify,
            policy,
            sleep=self.sleep,
            clock=lambda: self.now,
        )


async def test_a_healthy_model_is_asked_once() -> None:
    models = Models(main=["patch"])

    assert await models.ask("main", "spare") == ("patch", "main")
    assert models.calls == ["main"]
    assert models.switches == []


async def test_a_short_outage_is_retried_with_growing_pauses() -> None:
    models = Models(main=[DOWN, DOWN, "patch"])

    assert await models.ask("main", "spare") == ("patch", "main")
    assert models.delays == [1, 2]
    assert [(item.kind, item.call, item.max_calls) for item in models.switches] == [
        ("retry", 2, 3),
        ("retry", 3, 3),
    ]


async def test_a_long_outage_moves_on_to_the_fallback() -> None:
    models = Models(main=[DOWN, DOWN, DOWN], spare=["patch"])

    assert await models.ask("main", "spare") == ("patch", "spare")
    last = models.switches[-1]
    assert (last.kind, last.model, last.next_model) == ("fallback", "main", "spare")
    assert last.reason == "main: down"


@pytest.mark.parametrize(
    "error", [ModelConfigurationError("main: not pulled"), ModelTimeoutError("main: too slow")]
)
async def test_an_error_that_would_repeat_is_not_retried(error: ModelError) -> None:
    # A missing model stays missing, and a call that ran into the time limit would only
    # spend the same minutes again.
    models = Models(main=[error], spare=["patch"])

    assert await models.ask("main", "spare") == ("patch", "spare")
    assert models.calls == ["main", "spare"]
    assert models.delays == []


async def test_a_slow_failure_does_not_multiply_the_waiting_time() -> None:
    models = Models(main=[DOWN, DOWN, DOWN], spare=["patch"])
    models.seconds_per_call = 50

    await models.ask("main", "spare")

    # The second failure is past the 60 second window, so there is no third call.
    assert models.calls == ["main", "main", "spare"]


async def test_a_retry_that_hangs_only_gets_the_time_that_is_left() -> None:
    calls: list[str] = []

    async def call(model: str) -> str:
        calls.append(model)
        if model == "spare":
            return "patch"
        if len(calls) == 1:
            raise DOWN
        await asyncio.sleep(30)
        raise AssertionError("unreachable")

    models = Models()
    policy = RetryPolicy(max_calls=3, base_delay_seconds=0, window_seconds=0.05)

    answer = await asyncio.wait_for(
        ask_with_recovery(["main", "spare"], call, models.notify, policy), timeout=5
    )

    assert answer == ("patch", "spare")
    assert calls == ["main", "main", "spare"]
    assert "main did not answer within" in models.switches[-1].reason


async def test_every_reason_is_reported_when_no_model_answers() -> None:
    models = Models(main=[DOWN] * 3, spare=[ModelConfigurationError("spare: not pulled")])

    with pytest.raises(ModelError, match="main: down; spare: not pulled"):
        await models.ask("main", "spare")


async def test_an_unusable_answer_is_not_an_outage() -> None:
    models = Models(main=[PatchRejectedError("bad edit")], spare=["patch"])

    with pytest.raises(PatchRejectedError):
        await models.ask("main", "spare")

    assert models.calls == ["main"]


async def test_cancelling_during_a_pause_stops_at_once() -> None:
    models = Models(main=[DOWN, "patch"])
    policy = RetryPolicy(max_calls=3, base_delay_seconds=60, window_seconds=600)
    task = asyncio.create_task(ask_with_recovery(["main"], models.call, models.notify, policy))
    await models.notified.wait()

    task.cancel()

    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(task, timeout=1)
    assert models.calls == ["main"]


def registry(**changes: object) -> CachingLLMProviderRegistry:
    settings = Settings(chat_model="main:1b", fallback_model="spare:1b", use_llm=True)
    return CachingLLMProviderRegistry(settings.model_copy(update=changes))


@pytest.mark.parametrize(
    ("make", "model", "expected"),
    [
        (lambda: registry(), None, ["main:1b", "spare:1b"]),
        (lambda: registry(), "other:1b", ["other:1b", "spare:1b"]),
        (lambda: registry(), "spare:1b", ["spare:1b"]),
        (lambda: registry(fallback_model=""), None, ["main:1b"]),
        # Without a model the built-in rewrites answer; there is nothing to fall back from.
        (lambda: registry(use_llm=False), None, ["main:1b"]),
    ],
)
def test_the_registry_lists_the_models_to_try(
    make: Callable[[], CachingLLMProviderRegistry], model: str | None, expected: list[str]
) -> None:
    assert make().candidates(model) == expected
