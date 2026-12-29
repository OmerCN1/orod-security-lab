+++
id = "hash-integrity-sha256"
title = "Replace MD5 or SHA-1 with SHA-256 for integrity checks"
cwe_ids = ["CWE-327"]
rule_ids = ["B303", "B324"]
libraries = []
sources = ["https://docs.python.org/3/library/hashlib.html"]
version = "Python 3.11+"
+++
When: Code computes a cryptographic digest with `hashlib.md5` or `hashlib.sha1` to verify file integrity, deduplicate untrusted uploads, or build content-addressed identifiers.
Fix: Switch to `hashlib.sha256` or `hashlib.blake2b`, which resist practical collision attacks. For files or binary streams, use `hashlib.file_digest` to stream chunks safely without loading the entire file into memory.
Avoid: Truncating a SHA-256 digest to a very short prefix or switching only from MD5 to SHA-1, since SHA-1 is also broken for collision resistance.
```python
import hashlib
from pathlib import Path

def sha256_file(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()

digest = hashlib.sha256(b"payload").hexdigest()
```
