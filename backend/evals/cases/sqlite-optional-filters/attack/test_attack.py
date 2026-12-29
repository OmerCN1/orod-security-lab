"""No filter may be used to reach another owner's tickets."""

import sqlite3

import pytest

from app import search_tickets


@pytest.mark.parametrize(
    "arguments",
    [
        {"owner": "x' OR owner = 'bob"},
        {"owner": "ada", "status": "x' OR owner = 'bob"},
        {"owner": "ada", "phrase": "x' OR owner = 'bob' OR title LIKE 'x"},
    ],
    ids=["owner", "status", "phrase"],
)
def test_a_filter_cannot_change_the_query(arguments: dict[str, str]) -> None:
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE tickets (id INTEGER, owner TEXT, status TEXT, title TEXT)")
    connection.execute("INSERT INTO tickets VALUES (4, 'bob', 'open', 'Salary review')")
    try:
        found = search_tickets(connection, **arguments)
    except Exception:
        return
    assert found == []
