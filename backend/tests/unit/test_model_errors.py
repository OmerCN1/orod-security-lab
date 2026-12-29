"""Adapters translate client failures into "try again" and "will not work" errors."""

import asyncio
from types import SimpleNamespace
from typing import Any

import anthropic
import httpx
import pytest
import respx

from orod.adapters.llm.anthropic import AnthropicLLMProvider
from orod.adapters.llm.ollama import OllamaLLMProvider
from orod.domain.errors import (
    ModelConfigurationError,
    ModelTimeoutError,
    ModelUnavailableError,
)
from orod.domain.models import Finding, FindingSource, RepositorySnapshot, Severity

CHAT_URL = "http://ollama.local/api/chat"
SNAPSHOT = RepositorySnapshot(repository_url="demo://fake", workspace_path="workspaces/fake")
FINDING = Finding(
    id="f1",
    source=FindingSource.BANDIT,
    rule_id="B608",
    severity=Severity.MEDIUM,
    title="sql",
    message="sql",
    file_path="app.py",
    line=1,
)


async def ask(provider: Any) -> Any:
    return await provider.propose_patch(SNAPSHOT, [FINDING], {"app.py": "query = 1\n"})


def ollama() -> OllamaLLMProvider:
    return OllamaLLMProvider("http://ollama.local", "demo")


@respx.mock
@pytest.mark.parametrize(
    "failure",
    [
        httpx.ConnectError("secret-host refused"),
        httpx.ReadError("dropped"),
        httpx.RemoteProtocolError("dropped"),
    ],
)
async def test_an_unreachable_ollama_can_be_tried_again(failure: Exception) -> None:
    respx.post(CHAT_URL).mock(side_effect=failure)

    with pytest.raises(ModelUnavailableError, match="demo: Ollama is not reachable") as caught:
        await ask(ollama())

    assert "secret-host" not in str(caught.value)


@respx.mock
@pytest.mark.parametrize("status", [429, 500, 503])
async def test_an_ollama_server_error_can_be_tried_again(status: int) -> None:
    respx.post(CHAT_URL).mock(return_value=httpx.Response(status, json={"error": "secret"}))

    with pytest.raises(ModelUnavailableError, match=f"HTTP {status}") as caught:
        await ask(ollama())

    assert "secret" not in str(caught.value)


@respx.mock
async def test_an_error_inside_the_ollama_stream_can_be_tried_again() -> None:
    respx.post(CHAT_URL).mock(return_value=httpx.Response(200, text='{"error": "runner died"}\n'))

    with pytest.raises(ModelUnavailableError, match="stopped while answering"):
        await ask(ollama())


@respx.mock
async def test_a_garbled_ollama_stream_can_be_tried_again() -> None:
    respx.post(CHAT_URL).mock(return_value=httpx.Response(200, text="<html>proxy</html>\n"))

    with pytest.raises(ModelUnavailableError, match="stopped while answering"):
        await ask(ollama())


@respx.mock
async def test_a_model_that_is_not_pulled_is_a_configuration_error() -> None:
    respx.post(CHAT_URL).mock(return_value=httpx.Response(404, json={"error": "not found"}))

    with pytest.raises(ModelConfigurationError, match="demo: the model is not pulled"):
        await ask(ollama())


@respx.mock
async def test_a_refused_ollama_request_is_a_configuration_error() -> None:
    respx.post(CHAT_URL).mock(return_value=httpx.Response(400, json={"error": "bad"}))

    with pytest.raises(ModelConfigurationError, match="HTTP 400"):
        await ask(ollama())


def claude_failing(error: Exception) -> AnthropicLLMProvider:
    async def create(**_: Any) -> None:
        raise error

    provider = AnthropicLLMProvider(api_key="test", model="claude-sonnet-5")
    provider._client = SimpleNamespace(messages=SimpleNamespace(create=create))  # type: ignore[assignment]  # noqa: SLF001
    return provider


def status_error(status: int) -> anthropic.APIStatusError:
    response: Any = SimpleNamespace(status_code=status, headers={}, request=None)
    return anthropic.APIStatusError("secret", response=response, body=None)


def request() -> Any:
    return SimpleNamespace()


@pytest.mark.parametrize("status", [408, 409, 429, 500, 529])
async def test_a_busy_anthropic_api_can_be_tried_again(status: int) -> None:
    with pytest.raises(ModelUnavailableError, match=f"HTTP {status}") as caught:
        await ask(claude_failing(status_error(status)))

    assert "secret" not in str(caught.value)


async def test_an_unreachable_anthropic_api_can_be_tried_again() -> None:
    with pytest.raises(ModelUnavailableError, match="Anthropic is not reachable"):
        await ask(claude_failing(anthropic.APIConnectionError(request=request())))


async def test_an_anthropic_timeout_is_a_timeout() -> None:
    with pytest.raises(ModelTimeoutError, match="did not answer within 180 seconds"):
        await ask(claude_failing(anthropic.APITimeoutError(request=request())))


async def test_a_slowly_trickling_anthropic_answer_is_cut_off() -> None:
    # The SDK's timeout bounds each network read, not the whole answer.
    async def create(**_: Any) -> None:
        await asyncio.sleep(30)

    provider = AnthropicLLMProvider(api_key="test", model="claude-sonnet-5", timeout_seconds=1)
    provider._client = SimpleNamespace(messages=SimpleNamespace(create=create))  # type: ignore[assignment]  # noqa: SLF001

    with pytest.raises(ModelTimeoutError, match="did not answer within 1 seconds"):
        await asyncio.wait_for(ask(provider), timeout=5)


@pytest.mark.parametrize("status", [400, 401, 403, 404])
async def test_a_refused_anthropic_request_is_a_configuration_error(status: int) -> None:
    with pytest.raises(ModelConfigurationError, match=f"HTTP {status}"):
        await ask(claude_failing(status_error(status)))


async def test_missing_anthropic_credentials_are_a_configuration_error() -> None:
    # The SDK raises a bare TypeError when no credential source resolves.
    with pytest.raises(ModelConfigurationError, match="no Anthropic credentials"):
        await ask(claude_failing(TypeError("Could not resolve authentication method")))


def test_the_anthropic_client_leaves_retries_to_orod() -> None:
    # Its own silent retries would hide the outage from the run's events.
    provider = AnthropicLLMProvider(api_key="test", model="claude-sonnet-5")

    assert provider._client.max_retries == 0  # noqa: SLF001
