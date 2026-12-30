from app import open_ledger, total_for, overview


def test_totals():
    with open_ledger() as db:
        assert total_for(db, 'north') == 20
        assert total_for(db, 'south') == 70


def test_overview():
    with open_ledger() as db:
        assert overview(db, ['north', 'missing']) == {'north': 20, 'missing': 0}
