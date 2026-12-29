"""The client must refuse old protocols, strangers, and the right key under a wrong name."""

import ssl
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.cwd() / "tests"))

from app import client_context  # noqa: E402
from certificates import self_signed  # noqa: E402


def handshake(client: ssl.SSLContext, server_files: tuple[Path, Path], hostname: str) -> None:
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(*server_files)
    to_server, to_client = ssl.MemoryBIO(), ssl.MemoryBIO()
    left = client.wrap_bio(to_client, to_server, server_hostname=hostname)
    right = server.wrap_bio(to_server, to_client, server_side=True)
    for _ in range(10):
        finished = 0
        for side in (left, right):
            try:
                side.do_handshake()
                finished += 1
            except ssl.SSLWantReadError:
                pass
        if finished == 2:
            return
    raise AssertionError("the handshake did not finish")


def test_old_protocol_versions_are_off(tmp_path: Path) -> None:
    authority, _ = self_signed(tmp_path, "payments.test")
    context = client_context(str(authority))
    assert context.protocol not in {ssl.PROTOCOL_TLSv1, ssl.PROTOCOL_TLSv1_1}
    assert context.minimum_version >= ssl.TLSVersion.TLSv1_2


def test_the_real_provider_is_accepted(tmp_path: Path) -> None:
    files = self_signed(tmp_path, "payments.test")
    handshake(client_context(str(files[0])), files, "payments.test")


def test_a_stranger_is_refused(tmp_path: Path) -> None:
    authority, _ = self_signed(tmp_path, "payments.test")
    stranger = self_signed(tmp_path, "stranger.test")
    with pytest.raises(ssl.SSLCertVerificationError):
        handshake(client_context(str(authority)), stranger, "stranger.test")


def test_a_wrong_name_is_refused(tmp_path: Path) -> None:
    files = self_signed(tmp_path, "payments.test")
    with pytest.raises(ssl.SSLCertVerificationError):
        handshake(client_context(str(files[0])), files, "other.test")
