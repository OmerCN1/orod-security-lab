+++
id = "httpx-explicit-timeout"
title = "Pass an explicit httpx.Timeout on httpx requests"
cwe_ids = ["CWE-400"]
rule_ids = ["B113"]
libraries = ["httpx"]
sources = ["https://www.python-httpx.org/advanced/timeouts/"]
version = "httpx 0.24+"
+++
When: Code calls `httpx.get`, `httpx.post`, or `httpx.request` without a `timeout` keyword argument or with `timeout=None`.
Fix: Define a reusable `httpx.Timeout` with finite connect and read limits (such as `httpx.Timeout(10.0, connect=5.0)`) and pass `timeout=TIMEOUT` explicitly on each request call. Passing a finite `timeout=` directly on the call prevents indefinite hangs and clears B113.
Avoid: Setting `timeout=None` to avoid occasional slow-endpoint errors, which disables all timeout protections and keeps B113 firing.
```python
import httpx

TIMEOUT = httpx.Timeout(10.0, connect=5.0)

def fetch_status(url: str) -> dict:
    resp = httpx.get(url, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()
```
