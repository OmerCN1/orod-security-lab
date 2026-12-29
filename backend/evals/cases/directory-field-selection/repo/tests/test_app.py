from app import select_fields, preview

def test_list():
    assert select_fields("['name', 'team']", {'name': 'Ada', 'team': 'Ops'}) == {'name': 'Ada', 'team': 'Ops'}

def test_single():
    assert preview("'name'", {'name': 'Ada'}) == 'Ada'


def test_saved_fields():
    record = {'name': 'Ada', 'fields': ['name']}
    assert select_fields("record['fields']", record) == {'name': 'Ada'}
