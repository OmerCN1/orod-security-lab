+++
id = "symmetric-encryption-fernet"
title = "Use Fernet authenticated encryption instead of legacy ciphers or PyCrypto"
cwe_ids = ["CWE-327"]
rule_ids = ["B304", "B305", "B413"]
libraries = ["cryptography"]
sources = ["https://cryptography.io/en/latest/fernet/"]
version = "cryptography 3.0+"
+++
When: Code encrypts application data using deprecated `Crypto` (PyCrypto), DES, RC4, Blowfish, or unauthenticated AES-ECB/AES-CBC modes.
Fix: Replace legacy encryption with `cryptography.fernet.Fernet`, which provides authenticated symmetric encryption (encrypt-then-MAC) with random IVs and built-in timestamp support. Generate keys with `Fernet.generate_key()` and store them outside source control.
Avoid: Switching from DES to raw AES-CBC without a MAC, or keeping AES-ECB mode, which leaks plaintext patterns and allows ciphertext tampering.
```python
from cryptography.fernet import Fernet

key = Fernet.generate_key()
cipher = Fernet(key)

token = cipher.encrypt(b"sensitive record")
plaintext = cipher.decrypt(token)
```
