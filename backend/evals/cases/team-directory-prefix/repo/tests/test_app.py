from app import open_directory, find_people, count_people

def test_prefix():
    with open_directory() as db:
        assert find_people(db, 'blue', 'A') == ['Ada']

def test_count():
    with open_directory() as db:
        assert count_people(db, 'blue') == 2
