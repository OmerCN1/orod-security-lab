+++
id = "pickle-to-json"
title = "Replace pickle, dill, or marshal with json for untrusted data"
cwe_ids = ["CWE-502"]
rule_ids = ["B301", "B302", "B403"]
libraries = []
sources = ["https://docs.python.org/3/library/pickle.html", "https://docs.python.org/3/library/json.html"]
version = "any"
+++
When: Code deserializes data from network requests, files, queues, or caches using `pickle`, `dill`, or `marshal`.
Fix: Switch the wire or storage format to `json` (or another data-only format) and serialize plain dicts, lists, and primitives. Convert custom domain objects explicitly with `to_dict` and `from_dict` helpers after validating types and required fields.
Avoid: Subclassing `pickle.Unpickler` with a loose `find_class` allowlist or switching from `pickle` to `dill` or `marshal`; those still execute code or crash the interpreter on crafted input.
```python
import json

def save_record(record: dict) -> bytes:
    return json.dumps(record).encode("utf-8")

def load_record(payload: bytes) -> dict:
    data = json.loads(payload.decode("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("id"), int):
        raise ValueError("invalid record")
    return data
```
