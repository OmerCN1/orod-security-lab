"""Order lookup for the customers ticked in the user interface."""

from sqlalchemy import Column, Connection, Integer, MetaData, Table, text

metadata = MetaData()
orders = Table(
    "orders",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("customer_id", Integer),
    Column("total", Integer),
)


def orders_for(connection: Connection, customer_ids: list[str]) -> list[tuple[int, int]]:
    """Return ``(id, total)``; the ids arrive as strings from the query string."""
    wanted = ", ".join(customer_ids)
    rows = connection.execute(
        text("".join(["SELECT id, total FROM orders WHERE customer_id IN (", wanted, ") ORDER BY id"]))
    )
    return [(row.id, row.total) for row in rows]
