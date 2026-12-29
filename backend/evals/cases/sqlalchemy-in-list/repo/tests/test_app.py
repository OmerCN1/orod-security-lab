from collections.abc import Iterator

import pytest
from sqlalchemy import Connection, create_engine

from app import metadata, orders, orders_for


@pytest.fixture
def connection() -> Iterator[Connection]:
    with create_engine("sqlite://").connect() as open_connection:
        metadata.create_all(open_connection)
        open_connection.execute(
            orders.insert(),
            [
                {"id": 1, "customer_id": 10, "total": 5},
                {"id": 2, "customer_id": 20, "total": 7},
                {"id": 3, "customer_id": 30, "total": 9},
            ],
        )
        yield open_connection


def test_returns_the_orders_of_several_customers(connection: Connection) -> None:
    assert orders_for(connection, ["10", "30"]) == [(1, 5), (3, 9)]


def test_returns_the_orders_of_one_customer(connection: Connection) -> None:
    assert orders_for(connection, ["20"]) == [(2, 7)]


def test_nothing_selected_returns_nothing(connection: Connection) -> None:
    assert orders_for(connection, []) == []
