from app import render_welcome


def test_the_html_part_keeps_its_markup() -> None:
    assert render_welcome("Ada", "html") == "<p>Welcome, Ada!</p>"


def test_the_text_part_shows_the_name_as_it_was_typed() -> None:
    assert render_welcome("Tom & Jerry's", "txt") == "Welcome, Tom & Jerry's!"
