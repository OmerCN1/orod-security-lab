+++
id = "password-hashing-stdlib-scrypt"
title = "Hash passwords with stdlib hashlib.scrypt when Argon2 is unavailable"
cwe_ids = ["CWE-327"]
rule_ids = ["B303", "B324"]
libraries = []
sources = ["https://docs.python.org/3/library/hashlib.html#hashlib.scrypt", "https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html"]
version = "Python 3.6+"
+++
When: Code hashes user passwords with `hashlib.md5` or `hashlib.sha1` in a file that cannot add third-party packages like `argon2-cffi`.
Fix: Use the standard library's memory-hard `hashlib.scrypt` with a fresh 16-byte random salt from `secrets.token_bytes(16)` and strong cost parameters (such as `n=2**14, r=8, p=1`, which fits within OpenSSL's default 32 MiB memory limit). Store the salt alongside the derived key and verify candidates using `hmac.compare_digest`.
Avoid: Substituting plain `hashlib.sha256` with a salt for passwords, because fast hashes remain vulnerable to offline GPU brute-forcing.
```python
import hashlib
import hmac
import secrets

def hash_password(password: str) -> tuple[bytes, bytes]:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return salt, dk

def verify_password(password: str, salt: bytes, expected: bytes) -> bool:
    actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return hmac.compare_digest(actual, expected)
```
