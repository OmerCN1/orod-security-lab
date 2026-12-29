from fastapi.testclient import TestClient

from app import app, database

client = TestClient(app)


def test_lists_the_matching_products_in_order() -> None:
    page = client.get("/products", params={"q": "lamp"})

    assert page.headers["content-type"].startswith("text/html")
    assert "<h1>Results for lamp</h1>" in page.text
    assert "<ul><li>Desk lamp: 20</li><li>Floor lamp: 45</li></ul>" in page.text


def test_an_empty_search_lists_everything() -> None:
    assert client.get("/products").text.count("<li>") == 3


def test_a_new_product_shows_up() -> None:
    database.execute("INSERT INTO products VALUES ('Stool', 15)")
    assert "<li>Stool: 15</li>" in client.get("/products", params={"q": "Stool"}).text
    database.execute("DELETE FROM products WHERE name = 'Stool'")
