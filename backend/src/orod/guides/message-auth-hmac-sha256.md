+++
id = "message-auth-hmac-sha256"
title = "Authenticate messages with HMAC-SHA256 and constant-time comparison"
cwe_ids = ["CWE-327"]
rule_ids = ["B303", "B324"]
libraries = []
sources = ["https://docs.python.org/3/library/hmac.html"]
version = "any"
+++
When: Code signs webhooks, cookies, or API payloads by concatenating a secret with a message and hashing with MD5, SHA-1, or plain SHA-256.
Fix: Use `hmac.new` (or `hmac.digest`) with `hashlib.sha256` and a high-entropy secret key. Always verify received signatures with `hmac.compare_digest` to prevent timing side-channel leaks.
Avoid: Using `hashlib.sha256(secret + message)` directly, which is vulnerable to length-extension attacks, or comparing signatures with `==`.
```python
import hashlib
import hmac

def sign_payload(key: bytes, payload: bytes) -> str:
    return hmac.new(key, payload, hashlib.sha256).hexdigest()

def verify_payload(key: bytes, payload: bytes, signature: str) -> bool:
    expected = sign_payload(key, payload)
    return hmac.compare_digest(expected, signature)
```
