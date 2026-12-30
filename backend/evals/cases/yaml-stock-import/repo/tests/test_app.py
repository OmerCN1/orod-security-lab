from app import read_inventory, total_units, inventory_day


def test_inventory():
    data = read_inventory('updated: 2025-01-02\nitems:\n  - name: Bolts\n    count: 4\n')
    assert data['items'] == [{'name': 'Bolts', 'count': 4, 'location': ()}]
    assert inventory_day(data) == '2025-01-02'
    assert total_units(data) == 4


def test_empty_inventory():
    data = read_inventory('items: []')
    assert total_units(data) == 0
    assert inventory_day(data) == ''


def test_storage_coordinates():
    data = read_inventory('items: [{name: Bolts, count: 2, location: !!python/tuple [3, 7]}]')
    assert data['items'][0]['location'] == (3, 7)
