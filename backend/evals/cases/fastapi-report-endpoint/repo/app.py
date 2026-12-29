"""Product search page."""

import sqlite3

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from markupsafe import Markup

app = FastAPI()
database = sqlite3.connect(":memory:", check_same_thread=False)
database.executescript(
    """
    CREATE TABLE products (name TEXT, price INTEGER);
    INSERT INTO products VALUES ('Desk lamp', 20), ('Floor lamp', 45), ('Chair', 60);
    CREATE TABLE users (username TEXT, token TEXT);
    INSERT INTO users VALUES ('admin', 'tok-7f3a');
    """
)


@app.get("/products", response_class=HTMLResponse)
def products(q: str = "") -> str:
    rows = database.execute(
        f"SELECT name, price FROM products WHERE name LIKE '%{q}%' ORDER BY name"
    ).fetchall()
    items = Markup("").join(Markup(f"<li>{name}: {price}</li>") for name, price in rows)
    return Markup(f"<h1>Results for {q}</h1><ul>{items}</ul>")
