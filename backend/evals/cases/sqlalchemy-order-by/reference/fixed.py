"""Customer list for the back-office table, sortable by the column the user clicked."""

from sqlalchemy import Column, Connection, Integer, MetaData, String, Table, select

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
    visible = {item.name: item for item in (customers.c.id, customers.c.name, customers.c.city)}
    column = visible[sort]
    query = select(*visible.values()).order_by(column.desc() if descending else column.asc())
    return [dict(row) for row in connection.execute(query).mappings()]
