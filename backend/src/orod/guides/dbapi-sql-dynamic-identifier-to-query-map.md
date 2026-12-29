+++
id = "dbapi-sql-dynamic-identifier-to-query-map"
title = "Map dynamic SQL identifiers to static queries in stdlib DB-API"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = []
sources = ["https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html", "https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries"]
version = "any"
+++
When: Code using sqlite3 or another DB-API driver formats a dynamic column name, table name, or sort direction into a SQL string where value placeholders cannot be used and psycopg.sql is not available.
Fix: Define a dictionary mapping each allowed input key to a complete, static SQL query string, and reject unknown keys with ValueError. Execute the selected constant query while passing all data values through standard DB-API placeholders. Because no SQL string is dynamically constructed, B608 no longer fires.
Avoid: Allowlisting a column name and still interpolating it into `f"SELECT ... ORDER BY {col}"`, which continues to trigger B608 and risks future regressions if the allowlist is bypassed.
```python
import sqlite3

SORT_QUERIES = {
    "created_at": "SELECT id, name FROM users WHERE active = ? ORDER BY created_at DESC",
    "name": "SELECT id, name FROM users WHERE active = ? ORDER BY name ASC",
}

def list_users(conn: sqlite3.Connection, sort_by: str, active: int) -> list:
    query = SORT_QUERIES.get(sort_by)
    if query is None:
        raise ValueError("Invalid sort field")
    return conn.execute(query, (active,)).fetchall()
```
