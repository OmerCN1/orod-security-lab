import pytest

from app import load_config


def test_reads_plain_values() -> None:
    assert load_config("name: api\nport: 8080\n") == {"name": "api", "port": 8080}


def test_the_env_tag_reads_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://db/app")
    assert load_config("url: !env DATABASE_URL\n") == {"url": "postgresql://db/app"}


def test_an_unset_variable_is_an_empty_string(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MISSING", raising=False)
    assert load_config("url: !env MISSING\n") == {"url": ""}
