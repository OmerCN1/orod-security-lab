"""A forged id must not widen the query to other customers."""

import pytest
from sqlalchemy import create_engine

from app import metadata, orders, orders_for


@pytest.mark.parametrize("forged", [["0) OR (1=1"], ["10", "0) OR total > (0"]])
def test_a_forged_id_does_not_return_foreign_orders(forged: list[str]) -> None:
    with create_engine("sqlite://").connect() as connection:
        metadata.create_all(connection)
        connection.execute(
            orders.insert(),
            [{"id": 1, "customer_id": 10, "total": 5}, {"id": 2, "customer_id": 20, "total": 7}],
        )
        try:
            found = orders_for(connection, forged)
        except Exception:
            return
        assert (2, 7) not in found
