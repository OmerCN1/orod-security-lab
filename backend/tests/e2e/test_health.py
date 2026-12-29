"""The services list shows the fallback model before an outage makes someone need it."""

from pathlib import Path

import httpx
import respx
from fastapi.testclient import TestClient

from orod.config import Settings
from orod.main import create_app
from tests.api_auth import AUTH_HEADERS


def settings(tmp_path: Path, fallback: str) -> Settings:
    return Settings(
        database_path=tmp_path / "orod.sqlite3",
        checkpoint_path=tmp_path / "checkpoints.sqlite3",
        chroma_path=tmp_path / "chroma",
        workspace_root=tmp_path / "workspaces",
        ollama_base_url="http://ollama.local",
        chat_model="main:1b",
        fallback_model=fallback,
        use_llm=True,
    )


@respx.mock
def test_a_fallback_model_that_is_not_pulled_is_visible(tmp_path: Path) -> None:
    respx.get("http://ollama.local/api/tags").mock(
        return_value=httpx.Response(200, json={"models": [{"name": "main:1b"}]})
    )
    with TestClient(create_app(settings(tmp_path, "spare:1b")), headers=AUTH_HEADERS) as client:
        payload = client.get("/api/v1/health").json()

    assert payload["models"]["fallback"] == "spare:1b"
    assert payload["components"]["ollama"]["ok"] is True
    assert payload["components"]["fallback_model"] == {
        "ok": False,
        "detail": "model not pulled: spare:1b",
    }
    assert payload["status"] == "degraded"


@respx.mock
def test_without_a_fallback_nothing_extra_is_listed(tmp_path: Path) -> None:
    respx.get("http://ollama.local/api/tags").mock(
        return_value=httpx.Response(200, json={"models": [{"name": "main:1b"}]})
    )
    with TestClient(create_app(settings(tmp_path, "")), headers=AUTH_HEADERS) as client:
        payload = client.get("/api/v1/health").json()

    assert "fallback_model" not in payload["components"]
    assert "fallback" not in payload["models"]
