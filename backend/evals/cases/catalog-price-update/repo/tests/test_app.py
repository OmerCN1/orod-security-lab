from app import open_catalog, set_price, prices
import pytest


def test_change_one_item():
    with open_catalog() as db:
        assert set_price(db, 'pen', '5') == 1
        assert prices(db) == {'pen': 5, 'book': 9}


def test_missing_item():
    with open_catalog() as db:
        assert set_price(db, 'absent', 2) == 0


def test_negative_price():
    with open_catalog() as db:
        with pytest.raises(ValueError):
            set_price(db, 'pen', -1)
