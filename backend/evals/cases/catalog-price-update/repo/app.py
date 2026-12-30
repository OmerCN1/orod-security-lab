import sqlite3


def open_catalog():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE items (sku TEXT PRIMARY KEY, price INTEGER)')
    db.executemany('INSERT INTO items VALUES (?, ?)', [('pen', 3), ('book', 9)])
    return db


def set_price(db, sku, price):
    amount = int(price)
    if amount < 0:
        raise ValueError('negative price')
    query = "UPDATE items SET price = %d WHERE sku = '%s'" % (amount, sku)
    cursor = db.execute(query)
    db.commit()
    return cursor.rowcount


def prices(db):
    return dict(db.execute('SELECT sku, price FROM items'))
