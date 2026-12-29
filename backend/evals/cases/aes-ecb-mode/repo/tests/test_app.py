import pytest

from app import decrypt, encrypt

KEY = bytes(range(32))


@pytest.mark.parametrize("note", [b"", b"short", b"exactly 16 bytes", b"longer " * 20])
def test_a_note_survives_the_round_trip(note: bytes) -> None:
    assert decrypt(KEY, encrypt(KEY, note)) == note


def test_the_note_is_not_readable() -> None:
    assert b"meet at noon" not in encrypt(KEY, b"please meet at noon today")
