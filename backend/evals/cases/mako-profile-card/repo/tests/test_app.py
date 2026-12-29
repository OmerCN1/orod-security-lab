from app import render_card, render_member

def test_card():
    assert render_card('Ada', 'Engineer') == '<h2>Ada</h2><p>Engineer</p>'

def test_default():
    assert render_member({}) == '<h2>Guest</h2><p></p>'
