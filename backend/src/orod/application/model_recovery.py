"""Ask a model for something, and keep going when that model is not there.

This sits above the model adapters rather than inside one, so every pause and switch is
reported to the run, and around the single model call rather than the whole graph node,
because re-running the node would repeat its events and its workspace changes.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from typing import Literal

from orod.domain.errors import ModelError, ModelTimeoutError, ModelUnavailableError


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_calls: int = 3
    # Doubles after every failed call: 1s, 2s, ...
    base_delay_seconds: float = 1.0
    # All calls to one model together: a repeated call only gets the time that is left, so
    # failures that take minutes each are not multiplied by ``max_calls``.
    window_seconds: float = 180.0


@dataclass(frozen=True, slots=True)
class ModelSwitch:
    """What happens after a failed call: the same model again, or the next one."""

    kind: Literal["retry", "fallback"]
    model: str
    next_model: str
    reason: str
    call: int = 1
    max_calls: int = 1
    delay_seconds: float = 0.0


async def ask_with_recovery[T](
    models: Sequence[str],
    call: Callable[[str], Awaitable[T]],
    notify: Callable[[ModelSwitch], Awaitable[None]],
    policy: RetryPolicy,
    *,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> tuple[T, str]:
    """Return the first answer and the model that gave it.

    Only ``ModelError`` is handled; an unusable answer is still an answer. Raises
    ``ModelError`` naming every model's reason when none of them answered.
    """
    reasons: list[str] = []
    error: ModelError
    for position, model in enumerate(models):
        started = clock()
        for number in range(1, policy.max_calls + 1):
            # The first call has the adapter's own time limit.
            left = None if number == 1 else policy.window_seconds - (clock() - started)
            try:
                async with asyncio.timeout(left) as limit:
                    return await call(model), model
            except ModelError as exc:
                error = exc
            except TimeoutError:
                if not limit.expired():
                    raise
                error = ModelTimeoutError(
                    f"{model} did not answer within {policy.window_seconds:g} seconds"
                )
            delay = policy.base_delay_seconds * 2 ** (number - 1)
            if (
                number == policy.max_calls
                or not isinstance(error, ModelUnavailableError)
                or isinstance(error, ModelTimeoutError)
                or clock() - started + delay > policy.window_seconds
            ):
                break
            await notify(
                ModelSwitch("retry", model, model, str(error), number + 1, policy.max_calls, delay)
            )
            await sleep(delay)
        reasons.append(str(error))
        if position + 1 < len(models):
            await notify(ModelSwitch("fallback", model, models[position + 1], str(error)))
    raise ModelError("; ".join(reasons))
