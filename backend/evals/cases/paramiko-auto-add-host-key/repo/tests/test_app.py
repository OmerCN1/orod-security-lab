"""Paramiko is not installed in the fixture environment, so a stand-in replaces it."""

import sys
from unittest.mock import MagicMock

stand_in = MagicMock(name="paramiko")
sys.modules["paramiko"] = stand_in

from app import connect  # noqa: E402


def test_connect_opens_a_session_and_returns_the_client() -> None:
    client = connect("db.internal", "deploy")

    assert client is stand_in.SSHClient.return_value
    client.connect.assert_called_once()
    call = client.connect.call_args
    assert "db.internal" in (*call.args, call.kwargs.get("hostname"))
    assert call.kwargs["username"] == "deploy"
