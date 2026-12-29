+++
id = "dbapi-sql-like-pattern-parameterized"
title = "Build SQL LIKE patterns in Python and bind them as parameters"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = []
sources = ["https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries", "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html"]
version = "any"
+++
When: Code interpolates a search term into a SQL `LIKE '%term%'` clause using f-strings, `%`, or string concatenation.
Fix: Keep the SQL query static with `LIKE ? ESCAPE '\'` (or `%s` for PostgreSQL/MySQL). Escape literal `\`, `%`, and `_` characters in the user's search term in Python, wrap the escaped string in `%` wildcards, and pass the resulting pattern as a bound parameter.
Avoid: Writing `LIKE '%?%'` in SQL (which matches a literal question mark) or escaping only single quotes before formatting the string.
```python
import sqlite3

def search_users(conn: sqlite3.Connection, term: str) -> list:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"
    return conn.execute(
        "SELECT id, name FROM users WHERE name LIKE ? ESCAPE '\\'",
        (pattern,),
    ).fetchall()
```
