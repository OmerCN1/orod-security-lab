from app import open_directory, find_people

def test_prefix_cannot_cross_team():
    with open_directory() as db:
        try:
            result = find_people(db, 'blue', "' OR team = 'red' -- ")
        except Exception:
            return
        assert 'Cleo' not in result
