from app import render


def test_render_fills_in_the_template() -> None:
    assert render("Hello {{ name }}, {{ count }} new", name="Ada", count="3") == "Hello Ada, 3 new"
