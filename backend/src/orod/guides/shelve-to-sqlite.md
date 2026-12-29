+++
id = "shelve-to-sqlite"
title = "Replace shelve with sqlite3 and JSON values"
cwe_ids = ["CWE-502"]
rule_ids = ["B301", "B403"]
libraries = []
sources = ["https://docs.python.org/3/library/shelve.html", "https://docs.python.org/3/library/sqlite3.html"]
version = "any"
+++
When: Code persists a local key-value store with `shelve.open`, which uses `pickle` under the hood on every read.
Fix: Replace `shelve` with `sqlite3` using a two-column table and JSON-encoded values. Use parameterized queries to read and write entries so loading a database file can never trigger arbitrary code execution.
Avoid: Keeping `shelve` and assuming local disk files cannot be tampered with, or wrapping `dbm` with `pickle.loads`.
```python
import json
import sqlite3

def set_item(conn: sqlite3.Connection, key: str, value: dict) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)")
    conn.execute(
        "REPLACE INTO kv (k, v) VALUES (?, ?)", (key, json.dumps(value))
    )
    conn.commit()

def get_item(conn: sqlite3.Connection, key: str) -> dict | None:
    row = conn.execute("SELECT v FROM kv WHERE k = ?", (key,)).fetchone()
    return json.loads(row[0]) if row else None
```
