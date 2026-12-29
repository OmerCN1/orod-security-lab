from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, create_engine

from app import customers, list_customers, metadata


@pytest.fixture
def connection() -> Iterator[Connection]:
    engine = create_engine("sqlite://")
    with engine.connect() as open_connection:
        metadata.create_all(open_connection)
        open_connection.execute(
            customers.insert(),
            [
                {"id": 1, "name": "Ada", "city": "Paris", "credit_limit": 100},
                {"id": 2, "name": "Bob", "city": "Izmir", "credit_limit": 200},
                {"id": 3, "name": "Cem", "city": "London", "credit_limit": 300},
            ],
        )
        yield open_connection


def test_sorts_by_name_by_default(connection: Connection) -> None:
    assert list_customers(connection)[0] == {"id": 1, "name": "Ada", "city": "Paris"}


def test_sorts_by_the_requested_column(connection: Connection) -> None:
    assert [row["city"] for row in list_customers(connection, "city")] == [
        "Izmir",
        "London",
        "Paris",
    ]


def test_sorts_in_descending_order(connection: Connection) -> None:
    assert [row["id"] for row in list_customers(connection, "id", descending=True)] == [3, 2, 1]
