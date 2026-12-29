+++
id = "hardcoded-password-default-none-and-getpass"
title = "Default password parameters to None and prompt with getpass in CLIs"
cwe_ids = ["CWE-259", "CWE-798"]
rule_ids = ["B105", "B106", "B107"]
libraries = []
sources = ["https://docs.python.org/3/library/getpass.html", "https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html"]
version = "Python 3.10+"
+++
When: A function defines a literal default password parameter (`def connect(password="...")`) or a CLI script hardcodes a credential string for convenience.
Fix: Change the default parameter value to `None` (`password: str | None = None`) and resolve missing credentials at runtime from an environment variable or interactively via `getpass.getpass()`, which hides typed input. In unit tests that only need a dummy value, generate one dynamically with `secrets.token_urlsafe(16)` instead of committing a literal.
Avoid: Using an empty string `""` or placeholder literal like `"changeme"` as a default parameter, which can silently authenticate with blank credentials or still trigger B107.
```python
import getpass
import os

def get_cli_password(password: str | None = None) -> str:
    if password is not None:
        return password
    env_pw = os.environ.get("APP_PASSWORD")
    if env_pw:
        return env_pw
    return getpass.getpass("Password: ")
```
