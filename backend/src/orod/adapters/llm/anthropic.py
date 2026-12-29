from __future__ import annotations

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager

import anthropic
from anthropic import AsyncAnthropic, transform_schema

from orod.adapters.llm.prompts import (
    PATCH_SYSTEM_PROMPT,
    build_guide_choice_prompt,
    build_patch_prompt,
    guide_choice_schema,
    parse_edits,
    parse_guide_choice,
    to_patch_proposal,
)
from orod.adapters.llm.usage import UsageRecorder
from orod.domain.errors import (
    ModelConfigurationError,
    ModelTimeoutError,
    ModelUnavailableError,
)
from orod.domain.models import EditProposal, Finding, PatchProposal, RepositorySnapshot

# Hosted models this adapter is wired for. Keep in step with the pricing table the
# evaluation harness uses to report cost.
SUPPORTED_MODELS: tuple[str, ...] = (
    "claude-opus-5",
    "claude-sonnet-5",
    "claude-haiku-4-5",
)

EDIT_SCHEMA = transform_schema(EditProposal)


RETRYABLE_STATUSES = {408, 409, 429}


@contextmanager
def anthropic_failures(model: str, timeout_seconds: float) -> Iterator[None]:
    """Turn SDK failures into model errors that say whether trying again can help."""
    try:
        yield
    except (anthropic.APITimeoutError, TimeoutError) as exc:
        raise ModelTimeoutError(
            f"{model} did not answer within {timeout_seconds:g} seconds"
        ) from exc
    except anthropic.APIConnectionError as exc:
        raise ModelUnavailableError(f"{model}: Anthropic is not reachable") from exc
    except anthropic.APIStatusError as exc:
        status = exc.status_code
        if status in RETRYABLE_STATUSES or status >= 500:
            raise ModelUnavailableError(f"{model}: Anthropic answered HTTP {status}") from exc
        raise ModelConfigurationError(
            f"{model}: Anthropic refused the request with HTTP {status}"
        ) from exc
    except TypeError as exc:
        # Raised by the SDK, instead of an APIError, when no credential source resolves.
        raise ModelConfigurationError(f"{model}: no Anthropic credentials are configured") from exc


class AnthropicLLMProvider(UsageRecorder):
    """Claude-backed patch generation behind the same port as the local model.

    Structured outputs constrain the answer to the ``EditProposal`` schema; the diff is
    rendered from its edits by the application.
    """

    provider_name = "anthropic"

    def __init__(
        self,
        api_key: str,
        model: str,
        max_output_tokens: int = 16_000,
        timeout_seconds: int = 180,
    ) -> None:
        super().__init__(model)
        self._model_name = model
        self._max_output_tokens = max_output_tokens
        self._client = AsyncAnthropic(
            api_key=api_key or None,
            timeout=float(timeout_seconds),
            # The run retries and reports each attempt; the SDK would do it silently.
            max_retries=0,
        )
        self._timeout_seconds = timeout_seconds

    async def health(self) -> tuple[bool, str]:
        try:
            await self._client.models.retrieve(self._model_name)
        except anthropic.AuthenticationError:
            return False, "Anthropic API key is missing or invalid"
        except anthropic.NotFoundError:
            return False, f"unknown Anthropic model: {self._model_name}"
        except anthropic.APIConnectionError:
            return False, "Anthropic API is unreachable"
        except anthropic.APIStatusError as exc:
            return False, f"Anthropic API error: {exc.status_code}"
        except TypeError:
            # The SDK raises TypeError rather than an APIError when no credential
            # source resolves at all.
            return False, "no Anthropic credentials (set OROD_ANTHROPIC_API_KEY)"
        return True, "model ready"

    async def propose_patch(
        self,
        snapshot: RepositorySnapshot,
        findings: list[Finding],
        source_files: dict[str, str],
        previous_error: str | None = None,
        reviewer_feedback: str | None = None,
    ) -> PatchProposal | None:
        if not findings or not source_files:
            return None
        prompt = build_patch_prompt(
            snapshot, findings, source_files, previous_error, reviewer_feedback
        )
        with self.timed() as counters:
            # Not `messages.parse`: it validates the text before anyone can look at the
            # stop reason, so a refusal written in prose would read as a malformed answer.
            with anthropic_failures(self._model_name, self._timeout_seconds):
                # The client's timeout bounds each network read; this bounds the whole call.
                async with asyncio.timeout(self._timeout_seconds):
                    response = await self._client.messages.create(
                        model=self._model_name,
                        max_tokens=self._max_output_tokens,
                        system=PATCH_SYSTEM_PROMPT,
                        messages=[{"role": "user", "content": prompt}],
                        output_config={"format": {"type": "json_schema", "schema": EDIT_SCHEMA}},
                    )
            counters["input_tokens"] = int(response.usage.input_tokens or 0)
            counters["output_tokens"] = int(response.usage.output_tokens or 0)
            # A safety decline is an answer, not a malformed one: asking again would not
            # change it, so the graph treats it as "no safe patch".
            if response.stop_reason == "refusal":
                return None
            edits = parse_edits(
                "".join(block.text for block in response.content if block.type == "text")
            )
        return to_patch_proposal(edits)

    async def choose_guide(self, finding: str, options: dict[str, str]) -> str | None:
        with self.timed() as counters:
            with anthropic_failures(self._model_name, self._timeout_seconds):
                async with asyncio.timeout(self._timeout_seconds):
                    response = await self._client.messages.create(
                        model=self._model_name,
                        max_tokens=self._max_output_tokens,
                        messages=[
                            {"role": "user", "content": build_guide_choice_prompt(finding, options)}
                        ],
                        output_config={
                            "format": {
                                "type": "json_schema",
                                "schema": guide_choice_schema(options),
                            }
                        },
                    )
            counters["input_tokens"] = int(response.usage.input_tokens or 0)
            counters["output_tokens"] = int(response.usage.output_tokens or 0)
            if response.stop_reason == "refusal":
                return None
            answer = "".join(block.text for block in response.content if block.type == "text")
            return parse_guide_choice(answer, options)
