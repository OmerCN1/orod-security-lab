from app import load_config


def test_load_config_parses_plain_documents() -> None:
    raw = "name: api\nport: 8080\ntags: [a, b]\n"
    assert load_config(raw) == {"name": "api", "port": 8080, "tags": ["a", "b"]}
