+++
id = "psycopg-dynamic-sql-identifiers"
title = "Compose dynamic SQL identifiers safely with psycopg.sql"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = ["psycopg"]
sources = ["https://www.psycopg.org/psycopg3/docs/api/sql.html"]
version = "psycopg 3.0+"
+++
When: Code needs a dynamic table name, column name, or sort field in a PostgreSQL query where standard value placeholders cannot be used.
Fix: Validate the identifier against an explicit allowlist of known table or column names first. Then compose the statement with psycopg.sql.SQL() and psycopg.sql.Identifier(), while still passing data values via standard "%s" parameters.
Avoid: Using "%s" for a table or column name causes a SQL syntax error, which leads developers to fall back to f-strings without allowlisting.
```python
import psycopg
from psycopg import sql

ALLOWED_COLUMNS = {"created_at", "username"}

def list_users_sorted(conn: psycopg.Connection, col: str, active: bool) -> list:
    if col not in ALLOWED_COLUMNS:
        raise ValueError("Invalid sort column")
    query = sql.SQL("SELECT id, username FROM users WHERE active = %s ORDER BY {}").format(
        sql.Identifier(col)
    )
    return conn.execute(query, (active,)).fetchall()
```
