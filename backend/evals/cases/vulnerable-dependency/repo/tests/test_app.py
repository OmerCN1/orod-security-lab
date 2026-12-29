from app import load_config


def test_load_config_parses_a_mapping() -> None:
    assert load_config("name: api\nport: 8080\n") == {"name": "api", "port": 8080}


def test_load_config_ignores_other_documents() -> None:
    assert load_config("- a\n- b\n") == {}
