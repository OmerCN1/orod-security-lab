"""Order line ingestion and summary helpers."""

from xml.etree import ElementTree


def read_order(text):
    parse = ElementTree.fromstring
    root = parse(text)
    if root.tag != 'order':
        raise ValueError('expected order')
    lines = []
    for node in root.findall('line'):
        lines.append({'name': node.findtext('name', ''), 'qty': int(node.findtext('qty', '0'))})
    return {'id': root.get('id', ''), 'lines': lines}


def units(order):
    return sum(line['qty'] for line in order['lines'])


def names(order):
    return [line['name'] for line in order['lines']]
