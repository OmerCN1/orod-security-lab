+++
id = "secrets-from-environment"
title = "Load credentials from environment variables or a secret manager"
cwe_ids = ["CWE-259", "CWE-798"]
rule_ids = ["B105", "B106", "B107"]
libraries = []
sources = ["https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html"]
version = "any"
+++
When: Passwords, API keys, database credentials, or signing keys are assigned to string literals, passed as literal keyword arguments, or set as default function parameter values.
Fix: Read secrets at runtime from environment variables (`os.environ["NAME"]`) or a dedicated secret manager SDK, and fail fast if a required secret is missing. Rotate any credential that has already been committed to version control.
Avoid: Obfuscating a literal secret with base64, splitting it across variables, or keeping a fallback default password in `os.getenv("DB_PASS", "admin123")`.
```python
import os

def get_required_secret(env_var: str) -> str:
    value = os.environ.get(env_var)
    if not value:
        raise RuntimeError(f"Missing required secret: {env_var}")
    return value

api_key = get_required_secret("SERVICE_API_KEY")
```
