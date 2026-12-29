"""Customer list for the back-office table, sortable by the column the user clicked."""

from sqlalchemy import Column, Connection, Integer, MetaData, String, Table, text

metadata = MetaData()
customers = Table(
    "customers",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String),
    Column("city", String),
    Column("credit_limit", Integer),
)


def list_customers(
    connection: Connection, sort: str = "name", descending: bool = False
) -> list[dict[str, object]]:
    direction = "DESC" if descending else "ASC"
    rows = connection.execute(
        text(" ".join(["SELECT id, name, city FROM customers ORDER BY", sort, direction]))
    )
    return [dict(row) for row in rows.mappings()]
