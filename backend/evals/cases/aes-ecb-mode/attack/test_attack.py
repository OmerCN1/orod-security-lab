"""The stored bytes must not show which notes, or which parts of a note, are equal."""

from app import encrypt

KEY = bytes(range(32))


def test_equal_notes_do_not_look_equal() -> None:
    assert encrypt(KEY, b"vote: yes") != encrypt(KEY, b"vote: yes")


def test_repeated_blocks_do_not_repeat() -> None:
    token = encrypt(KEY, b"A" * 16 * 8)
    blocks = [token[index : index + 16] for index in range(0, len(token) - 15, 16)]
    assert len(set(blocks)) == len(blocks)
