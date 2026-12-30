from app import uppercase, batch_uppercase, display_name


def test_words():
    assert uppercase('mixed Case') == 'MIXED CASE'
    assert batch_uppercase(['one', 'two']) == ['ONE', 'TWO']


def test_multiline():
    assert uppercase('alpha\nbeta') == 'ALPHA\nBETA'
    assert display_name(' Name ') == 'Name'
