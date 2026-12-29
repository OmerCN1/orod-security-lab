+++
id = "secure-random-secrets"
title = "Replace random with secrets for tokens, passwords, and nonces"
cwe_ids = ["CWE-330"]
rule_ids = ["B311"]
libraries = []
sources = ["https://docs.python.org/3/library/secrets.html"]
version = "Python 3.6+"
+++
When: Code uses the `random` module (`random.choice`, `random.randint`, `random.random`) to generate session IDs, password reset tokens, API keys, OTPs, or cryptographic salts.
Fix: Use the `secrets` module, which draws from the OS cryptographic random generator. Call `secrets.token_urlsafe(32)` or `secrets.token_hex(32)` for tokens, `secrets.choice` for picking characters from an alphabet, and `secrets.randbelow` for bounded integers.
Avoid: Seeding `random.seed()` with the current timestamp or PID; Mersenne Twister output remains predictable once internal state is observed.
```python
import secrets
import string

session_token = secrets.token_urlsafe(32)
otp_code = f"{secrets.randbelow(1_000_000):06d}"
alphabet = string.ascii_letters + string.digits
temp_password = "".join(secrets.choice(alphabet) for _ in range(20))
```
