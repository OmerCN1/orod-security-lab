+++
id = "sqlite-sql-in-clause-to-json-each"
title = "Bind dynamic SQLite IN lists with json_each instead of formatting"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = []
sources = ["https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries", "https://www.sqlite.org/json1.html#jeach"]
version = "Python 3.11+"
+++
When: Code builds a variable-length SQLite `IN (...)` clause by formatting values or dynamically concatenated `?` placeholders into a SQL string.
Fix: Keep the SQL statement completely static using SQLite's built-in `json_each(?)` table-valued function (`WHERE id IN (SELECT value FROM json_each(?))`) and pass `json.dumps(values)` as a single bound parameter. Return early for empty lists if needed. Because the SQL text is constant, injection is impossible and B608 clears.
Avoid: Joining user values directly into `IN (...)` or dynamically concatenating `",".join("?" for _ in ids)` into an f-string, which still triggers B608.
```python
import json
import sqlite3

def fetch_users_by_ids(conn: sqlite3.Connection, user_ids: list[int]) -> list:
    if not user_ids:
        return []
    query = (
        "SELECT id, name FROM users "
        "WHERE id IN (SELECT value FROM json_each(?))"
    )
    return conn.execute(query, (json.dumps(user_ids),)).fetchall()
```
