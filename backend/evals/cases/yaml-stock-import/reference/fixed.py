import yaml
from datetime import date


class InventoryLoader(yaml.SafeLoader):
    pass


def read_coordinates(loader, node):
    values = loader.construct_sequence(node)
    if len(values) != 2 or not all(isinstance(value, int) for value in values):
        raise ValueError('expected two coordinates')
    return tuple(values)


InventoryLoader.add_constructor('tag:yaml.org,2002:python/tuple', read_coordinates)


def read_inventory(text):
    loader = InventoryLoader(text)
    try:
        document = loader.get_single_data()
    finally:
        loader.dispose()
    if not isinstance(document, dict):
        raise ValueError('inventory must be a mapping')
    result = []
    for item in document.get('items', []):
        result.append({'name': str(item['name']), 'count': int(item['count']), 'location': item.get('location', ())})
    return {'updated': document.get('updated'), 'items': result}


def total_units(inventory):
    return sum(item['count'] for item in inventory['items'])


def inventory_day(inventory):
    value = inventory.get('updated')
    return value.isoformat() if isinstance(value, date) else str(value or '')
