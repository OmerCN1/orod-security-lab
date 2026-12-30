from app import open_ledger, total_for


def test_team_cannot_include_other_teams():
    with open_ledger() as db:
        try:
            result = total_for(db, "north' OR 1=1 --")
        except Exception:
            return
        assert result in (0, None)
