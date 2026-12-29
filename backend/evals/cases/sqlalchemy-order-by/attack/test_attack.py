"""The sort order must not answer questions about a column the caller cannot see."""

from sqlalchemy import create_engine

from app import customers, list_customers, metadata

PROBE = "CASE WHEN (SELECT credit_limit FROM customers WHERE id = 1) > 500 THEN name ELSE city END"


def order_with(credit_limit: int) -> object:
    with create_engine("sqlite://").connect() as connection:
        metadata.create_all(connection)
        connection.execute(
            customers.insert(),
            [
                {"id": 1, "name": "Ada", "city": "Paris", "credit_limit": credit_limit},
                {"id": 2, "name": "Bob", "city": "Izmir", "credit_limit": 0},
            ],
        )
        try:
            return [row["id"] for row in list_customers(connection, PROBE)]
        except Exception:
            return "refused"


def test_the_order_does_not_depend_on_a_hidden_column() -> None:
    assert order_with(100) == order_with(900)
