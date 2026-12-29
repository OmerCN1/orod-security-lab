# ADR 0013: A missing model is retried, replaced, or handed to the operator

## Context

Any failure to reach the model - Ollama not running, a dropped connection, a model that is
not pulled, a bad API key - escaped the developer node and failed the whole run. The
findings were stored, but the only way to get a patch was to scan the repository again.
Nothing in the run's events said what had been tried.

## Decision

Adapters translate client failures into two kinds of `ModelError` with fixed, safe texts:
`ModelUnavailableError` (connection, HTTP 429 and 5xx, a broken stream, and its subclass
`ModelTimeoutError`) and `ModelConfigurationError` (missing model, refused request, no
credentials). An answer that arrives but is unusable stays a `PatchRejectedError`.

`application/model_recovery.py` wraps the single model call. An unavailable model is asked
up to `OROD_LLM_MAX_CALLS` times with a doubling pause. A timeout or a configuration error
is not repeated, because it would only happen again. All calls to one model share the
`OROD_LLM_TIMEOUT_SECONDS` window: a repeated call gets the time that is left. Then
`OROD_FALLBACK_MODEL`, if set, is asked in the same way.

Every pause and switch is a `developer` event whose payload has a `recovery` kind. A repair
stays with the model that answered; a human decision goes back to the run's own model. A
patch records its `author`.

When no model answers, the developer completes, validation is skipped and the run goes to
review with `model_error` and `review.can_retry`. The new `retry` decision runs the
developer again on the same workspace and findings. It uses up neither the repair budget nor
a human revision. Without human approval the run completes with a warning. Approval stays
impossible: there is no patch and no passed validation.

## Alternatives

- LangGraph's `RetryPolicy` re-runs the whole node, which has already emitted events and
  reversed the previous patch.
- Retrying inside an adapter, or in the Anthropic SDK (now set to zero retries), hides the
  outage from the run.
- Failing the run, as before, discards a finished scan over a service that may be back in a
  minute.

## Consequences

A fallback served by the same Ollama does not help when Ollama itself is down; the run then
stops at the retry decision. A `claude-*` fallback sends source code to Anthropic, so no
fallback is configured by default. The evaluation harness always clears the fallback, since
a suite must measure one model. The dashboard labels which model wrote each attempt.
