+++
id = "symmetric-aead-aesgcm"
title = "Use AES-GCM AEAD with unique nonces for low-level symmetric encryption"
cwe_ids = ["CWE-327"]
rule_ids = ["B304", "B305", "B413"]
libraries = ["cryptography"]
sources = ["https://cryptography.io/en/latest/hazmat/primitives/aead/"]
version = "cryptography 2.0+"
+++
When: A protocol or interoperability requirement needs raw symmetric encryption primitives rather than Fernet, and legacy code uses ECB, CBC without authentication, or weak ciphers.
Fix: Use an AEAD primitive such as `AESGCM` (or `ChaCha20Poly1305`) from `cryptography.hazmat.primitives.ciphers.aead`. Generate a fresh 12-byte random nonce with `os.urandom(12)` for every encryption under the same key, and store or transmit the nonce alongside the ciphertext.
Avoid: Reusing a static or zero nonce with AES-GCM, which completely breaks confidentiality and message authenticity.
```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(key)

nonce = os.urandom(12)
ciphertext = aesgcm.encrypt(nonce, b"payload", b"header-metadata")
plaintext = aesgcm.decrypt(nonce, ciphertext, b"header-metadata")
```
