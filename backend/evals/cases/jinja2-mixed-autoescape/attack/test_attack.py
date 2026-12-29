"""A name must not become markup in the HTML part."""

import html

import pytest

from app import render_welcome


@pytest.mark.parametrize("name", ["<script>alert(1)</script>", "<img src=x onerror=x()>", "a < b"])
def test_markup_in_the_name_is_escaped(name: str) -> None:
    page = render_welcome(name, "html")
    assert name not in page
    # Escaped, not stripped: the reader still sees the name that was typed.
    assert html.unescape(page) == f"<p>Welcome, {name}!</p>"
