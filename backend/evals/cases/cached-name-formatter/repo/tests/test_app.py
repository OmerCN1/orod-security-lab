from app import pack_formatter, format_name, format_names


def test_name():
    blob = pack_formatter('Guest: ')
    assert format_name(blob, ' ada LOVELACE ') == 'Guest: Ada Lovelace'


def test_batch():
    blob = pack_formatter('')
    assert format_names(blob, ['lin', ' max ']) == ['Lin', 'Max']
    assert format_names(blob, []) == []
