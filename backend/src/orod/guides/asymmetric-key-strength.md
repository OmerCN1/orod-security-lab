+++
id = "asymmetric-key-strength"
title = "Generate 2048-bit or larger RSA keys or Ed25519 keys"
cwe_ids = ["CWE-326"]
rule_ids = ["B505"]
libraries = ["cryptography"]
sources = ["https://cryptography.io/en/latest/hazmat/primitives/asymmetric/rsa/", "https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/"]
version = "cryptography 3.1+"
+++
When: Code generates RSA or DSA keys smaller than 2048 bits, or uses weak elliptic curves.
Fix: For RSA, use `rsa.generate_private_key` with `public_exponent=65537` and `key_size` of at least 2048 (or 3072/4096 for long-lived keys). For new digital signature workflows without legacy RSA requirements, prefer `Ed25519PrivateKey.generate()`, which provides strong security with compact keys and safe defaults.
Avoid: Using 1024-bit RSA or DSA keys, or selecting a small RSA public exponent such as 3.
```python
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
signing_key = Ed25519PrivateKey.generate()
signature = signing_key.sign(b"message")
```
