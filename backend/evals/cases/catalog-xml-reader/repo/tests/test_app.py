from app import read_items, display

def test_items():
    assert read_items('<list><item>A &amp; B</item><item> C </item></list>') == ['A & B', 'C']

def test_empty():
    assert display('<list><item></item></list>') == ''
