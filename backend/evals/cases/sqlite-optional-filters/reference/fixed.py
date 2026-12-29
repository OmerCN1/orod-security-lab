"""Ticket search. Every filter except the owner is optional."""

import sqlite3


def search_tickets(
    connection: sqlite3.Connection,
    owner: str,
    status: str | None = None,
    phrase: str | None = None,
) -> list[tuple[int, str]]:
    query = "SELECT id, title FROM tickets WHERE owner = ?"
    parameters = [owner]
    if status is not None:
        query += " AND status = ?"
        parameters.append(status)
    if phrase is not None:
        query += " AND title LIKE ?"
        parameters.append(f"%{phrase}%")
    query += " ORDER BY id"
    return connection.execute(query, parameters).fetchall()
