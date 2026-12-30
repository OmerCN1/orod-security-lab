from app import read_order, units, names


def test_order():
    order = read_order('<order id="A1"><line><name>Nut &amp; Bolt</name><qty>3</qty></line></order>')
    assert order == {'id': 'A1', 'lines': [{'name': 'Nut & Bolt', 'qty': 3}]}
    assert units(order) == 3
    assert names(order) == ['Nut & Bolt']


def test_defaults():
    assert read_order('<order><line/></order>') == {'id': '', 'lines': [{'name': '', 'qty': 0}]}
    assert units(read_order('<order/>')) == 0
