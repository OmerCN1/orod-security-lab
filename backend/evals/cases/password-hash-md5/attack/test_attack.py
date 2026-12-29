"""A stolen table must not be crackable with one precomputed list of fast hashes."""

import time

from app import hash_password


def test_equal_passwords_do_not_share_a_hash() -> None:
    assert hash_password("hunter2") != hash_password("hunter2")


def test_one_guess_is_expensive() -> None:
    # A plain digest takes about a microsecond; any password hash takes milliseconds.
    durations = []
    for _ in range(3):
        started = time.perf_counter()
        hash_password("hunter2")
        durations.append(time.perf_counter() - started)
    assert min(durations) > 0.001
