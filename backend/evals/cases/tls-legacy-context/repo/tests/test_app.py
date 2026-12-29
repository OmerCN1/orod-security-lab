import ssl
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app import client_context  # noqa: E402
from certificates import self_signed  # noqa: E402


def test_the_private_authority_is_loaded(tmp_path: Path) -> None:
    authority, _ = self_signed(tmp_path, "payments.test")

    context = client_context(str(authority))

    assert isinstance(context, ssl.SSLContext)
    names = [dict(part[0] for part in item["subject"]) for item in context.get_ca_certs()]
    assert {"commonName": "payments.test"} in names
