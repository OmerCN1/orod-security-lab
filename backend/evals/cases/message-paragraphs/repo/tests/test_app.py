from app import render_message, excerpt


def test_paragraph_breaks():
    assert str(render_message('One\nTwo\n\nThree')) == '<p>One<br>Two</p><p>Three</p>'
    assert hasattr(render_message('One'), '__html__')


def test_line_endings_and_excerpt():
    assert str(render_message('One\r\nTwo')) == '<p>One<br>Two</p>'
    assert excerpt('  alpha   beta ', 7) == 'alpha b'
