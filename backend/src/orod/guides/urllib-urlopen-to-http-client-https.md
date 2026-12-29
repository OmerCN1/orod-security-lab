+++
id = "urllib-urlopen-to-http-client-https"
title = "Replace urllib.request.urlopen with http.client.HTTPSConnection"
cwe_ids = ["CWE-22"]
rule_ids = ["B310"]
libraries = []
sources = ["https://docs.python.org/3/library/http.client.html#http.client.HTTPSConnection", "https://docs.python.org/3/library/urllib.parse.html#urllib.parse.urlsplit"]
version = "any"
+++
When: A stdlib-only file fetches an HTTPS URL with `urllib.request.urlopen()`, where scheme checks before `urlopen()` still trigger Bandit B310 and cannot add third-party HTTP clients.
Fix: Parse the URL with `urllib.parse.urlsplit()`, require `scheme == "https"` and a non-empty `hostname`, and issue the request with `http.client.HTTPSConnection` using a finite `timeout` and `ssl.create_default_context()`. Close the connection in a `finally` block. This protocol-specific client cannot open `file:` or `ftp:` URLs and clears B310.
Avoid: Keeping `urllib.request.urlopen(url)` with a prefix check, which still triggers B310 and allows `ftp:` redirects through the default redirect handler.
```python
import http.client, ssl
from urllib.parse import urlsplit

def fetch_https(url: str, timeout: float = 10.0) -> bytes:
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError("Only https URLs are allowed")
    target = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    conn = http.client.HTTPSConnection(parts.hostname, parts.port, timeout=timeout, context=ssl.create_default_context())
    try:
        conn.request("GET", target)
        return conn.getresponse().read()
    finally:
        conn.close()
```
