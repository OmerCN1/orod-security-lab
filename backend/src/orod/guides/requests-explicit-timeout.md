+++
id = "requests-explicit-timeout"
title = "Set explicit connect and read timeouts on requests calls and sessions"
cwe_ids = ["CWE-400"]
rule_ids = ["B113"]
libraries = ["requests"]
sources = ["https://requests.readthedocs.io/en/latest/user/advanced/"]
version = "any"
+++
When: Code calls `requests.get`, `requests.post`, or `Session.request` without a `timeout` argument, allowing stalled peers to hang workers indefinitely.
Fix: Pass an explicit `timeout=(connect_seconds, read_seconds)` tuple on every request. This applies to calls on a `requests.Session` too, which has no default timeout of its own.
Avoid: Setting `timeout=None` (which disables timeouts completely) or using an excessively large timeout that still permits thread exhaustion under slowloris-style stalls.
```python
import requests

TIMEOUT = (5.0, 15.0)

def fetch_report(session: requests.Session, url: str) -> dict:
    response = session.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()
```
