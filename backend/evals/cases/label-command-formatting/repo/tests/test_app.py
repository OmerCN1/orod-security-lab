from app import format_label, manifest

def test_label():
    assert format_label('Ada Lovelace') == 'Ada Lovelace'

def test_batch():
    assert manifest(['one', 'two']) == 'one\ntwo'
