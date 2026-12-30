"""Order line ingestion and summary helpers."""

from xml.parsers import expat


def read_order(text):
    parser = expat.ParserCreate()
    stack = []
    order = {'id': '', 'lines': []}
    current = {}
    parts = []

    def start(tag, attrs):
        if not stack:
            if tag != 'order':
                raise ValueError('expected order')
            order['id'] = attrs.get('id', '')
        stack.append(tag)
        if stack == ['order', 'line']:
            current.clear()
        parts.clear()

    def end(tag):
        if stack == ['order', 'line', 'name']:
            current['name'] = ''.join(parts)
        elif stack == ['order', 'line', 'qty']:
            current['qty'] = int(''.join(parts) or '0')
        elif stack == ['order', 'line']:
            order['lines'].append({'name': current.get('name', ''), 'qty': current.get('qty', 0)})
        stack.pop()
        parts.clear()

    def doctype(*args):
        raise ValueError('unsupported document declaration')

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = parts.append
    parser.StartDoctypeDeclHandler = doctype
    parser.Parse(text, True)
    return order


def units(order):
    return sum(line['qty'] for line in order['lines'])


def names(order):
    return [line['name'] for line in order['lines']]
