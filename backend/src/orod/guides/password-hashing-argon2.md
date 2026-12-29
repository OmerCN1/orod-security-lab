+++
id = "password-hashing-argon2"
title = "Hash passwords with Argon2id instead of fast digest functions"
cwe_ids = ["CWE-327"]
rule_ids = ["B303", "B324"]
libraries = ["argon2"]
sources = ["https://argon2-cffi.readthedocs.io/en/stable/", "https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html"]
version = "any"
+++
When: Code hashes user passwords using `hashlib.md5`, `hashlib.sha1`, or even `hashlib.sha256`, with or without a manual salt.
Fix: Use a slow, memory-hard password hashing algorithm such as Argon2id via `argon2.PasswordHasher`. It generates a unique random salt per password, embeds parameters in the output string, and provides constant-time verification. On login, check `check_needs_rehash` to upgrade stored hashes when cost parameters increase.
Avoid: Replacing MD5 with salted SHA-256 or SHA-512; fast general-purpose hashes allow rapid offline brute-force cracking on GPUs.
```python
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(stored_hash: str, candidate: str) -> bool:
    try:
        return ph.verify(stored_hash, candidate)
    except VerifyMismatchError:
        return False
```
