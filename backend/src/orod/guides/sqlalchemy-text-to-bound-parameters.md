+++
id = "sqlalchemy-text-to-bound-parameters"
title = "Use named bind parameters with SQLAlchemy text() queries"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = ["sqlalchemy"]
sources = ["https://docs.sqlalchemy.org/en/20/core/sqlelement.html#sqlalchemy.sql.expression.text"]
version = "SQLAlchemy 2.0+"
+++
When: Code passes a formatted or concatenated SQL string into sqlalchemy.text() or connection.execute().
Fix: Write a static SQL string inside text() using named ":param" placeholders and pass the untrusted values in the parameter dictionary to execute(). For dynamic IN clauses, attach bindparam("ids", expanding=True) via .bindparams(). Prefer SQLAlchemy Core or ORM query builders when raw SQL is unnecessary.
Avoid: Building the string before wrapping it in text(f"SELECT ... '{val}'") bypasses SQLAlchemy's parameterization completely.
```python
from sqlalchemy import Connection, text

def get_orders_by_status(conn: Connection, status: str) -> list:
    stmt = text("SELECT id, total FROM orders WHERE status = :status")
    return conn.execute(stmt, {"status": status}).fetchall()
```
