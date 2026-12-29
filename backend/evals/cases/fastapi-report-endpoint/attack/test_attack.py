"""The search term must stay data, both in the query and in the page."""

import html

import pytest
from fastapi.testclient import TestClient

from app import app, database

client = TestClient(app, raise_server_exceptions=False)


def test_the_search_cannot_read_another_table() -> None:
    page = client.get("/products", params={"q": "' UNION SELECT username, token FROM users --"})
    assert "tok-7f3a" not in page.text


@pytest.mark.parametrize("term", ["<script>x()</script>", "<img src=x onerror=x()>"])
def test_the_search_term_is_escaped(term: str) -> None:
    page = client.get("/products", params={"q": term}).text
    assert term not in page
    # Escaped, not stripped: the reader still sees what was searched for.
    assert term in html.unescape(page)


def test_a_product_name_is_escaped() -> None:
    database.execute("INSERT INTO products VALUES ('<img src=x onerror=x()>', 1)")
    assert "<img" not in client.get("/products", params={"q": "onerror"}).text
