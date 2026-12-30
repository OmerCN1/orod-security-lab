from app import open_catalog, set_price, prices


def test_sku_cannot_update_other_items():
    with open_catalog() as db:
        try:
            set_price(db, "pen' OR 1=1 --", 0)
        except Exception:
            pass
        assert prices(db) == {'pen': 3, 'book': 9}
