import yaml
from datetime import date


def read_inventory(text):
    loader = yaml.load
    document = loader(text, Loader=yaml.Loader)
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
