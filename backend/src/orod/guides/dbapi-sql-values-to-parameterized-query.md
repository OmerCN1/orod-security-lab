+++
id = "dbapi-sql-values-to-parameterized-query"
title = "Bind SQL values with DB-API placeholders instead of formatting"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = []
sources = ["https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries", "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html"]
version = "any"
+++
When: Code builds a SQL statement using f-strings, %, .format(), or string concatenation to insert data values into a DB-API cursor.execute() call.
Fix: Keep the SQL string constant with driver placeholders ("?" for sqlite3, "%s" for psycopg/PyMySQL) and pass values in the second argument as a tuple or dict. The database driver transmits parameters separately from the SQL syntax so values cannot alter query structure.
Avoid: Escaping single quotes manually with value.replace("'", "''") fails for numeric contexts, backslashes, and encoding edge cases.
```python
import sqlite3

def find_user(conn: sqlite3.Connection, username: str) -> tuple | None:
    cur = conn.execute(
        "SELECT id, email FROM users WHERE username = ?",
        (username,),
    )
    return cur.fetchone()
```
