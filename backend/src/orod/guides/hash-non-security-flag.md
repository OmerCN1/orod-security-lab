+++
id = "hash-non-security-flag"
title = "Mark non-cryptographic MD5 or SHA-1 calls with usedforsecurity=False"
cwe_ids = ["CWE-327"]
rule_ids = ["B324"]
libraries = []
sources = ["https://docs.python.org/3/library/hashlib.html"]
version = "Python 3.9+"
+++
When: Code must emit MD5 or SHA-1 strictly for legacy protocol compatibility, cache keys, or non-adversarial ETags where collision resistance is not a security requirement.
Fix: Pass `usedforsecurity=False` to `hashlib.md5`, `hashlib.sha1`, or `hashlib.new`. This documents the non-security intent for static scanners and allows the call to run in FIPS-enabled OpenSSL environments. If an attacker can influence the input to cause collisions or forge tokens, migrate to SHA-256 instead.
Avoid: Adding `usedforsecurity=False` to password hashes, signatures, or integrity checks on untrusted data just to silence a scanner warning.
```python
import hashlib

def cache_key(namespace: str, item_id: str) -> str:
    raw = f"{namespace}:{item_id}".encode("utf-8")
    return hashlib.md5(raw, usedforsecurity=False).hexdigest()
```
