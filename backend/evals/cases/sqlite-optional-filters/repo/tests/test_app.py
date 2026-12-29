import sqlite3
from collections.abc import Iterator

import pytest

from app import search_tickets


@pytest.fixture
def connection() -> Iterator[sqlite3.Connection]:
    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE tickets (id INTEGER, owner TEXT, status TEXT, title TEXT)")
    database.executemany(
        "INSERT INTO tickets VALUES (?, ?, ?, ?)",
        [
            (1, "ada", "open", "Printer is broken"),
            (2, "ada", "closed", "Printer needs toner"),
            (3, "ada", "open", "New laptop"),
            (4, "bob", "open", "Printer on fire"),
        ],
    )
    yield database
    database.close()


def test_without_filters_returns_all_tickets_of_the_owner(connection: sqlite3.Connection) -> None:
    assert [row[0] for row in search_tickets(connection, "ada")] == [1, 2, 3]


def test_filters_by_status(connection: sqlite3.Connection) -> None:
    assert [row[0] for row in search_tickets(connection, "ada", status="open")] == [1, 3]


def test_the_phrase_matches_anywhere_in_the_title(connection: sqlite3.Connection) -> None:
    assert [row[0] for row in search_tickets(connection, "ada", phrase="toner")] == [2]


def test_filters_combine(connection: sqlite3.Connection) -> None:
    assert search_tickets(connection, "ada", "open", "Printer") == [(1, "Printer is broken")]
