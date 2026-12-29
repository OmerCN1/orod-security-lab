+++
id = "ssl-modern-client-context"
title = "Use ssl.create_default_context with TLS 1.2+ for TLS clients"
cwe_ids = ["CWE-327", "CWE-295"]
rule_ids = ["B502", "B503", "B504", "B323"]
libraries = []
sources = ["https://docs.python.org/3/library/ssl.html", "https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html"]
version = "Python 3.7+"
+++
When: Code uses `ssl._create_unverified_context()`, deprecated protocol constants like `ssl.PROTOCOL_TLSv1` or `ssl.PROTOCOL_SSLv23`, or constructs a bare `ssl.SSLContext` without certificate and hostname checks.
Fix: Create client contexts with `ssl.create_default_context()`, which enables certificate verification, hostname checking, and safe defaults. Explicitly set `ctx.minimum_version = ssl.TLSVersion.TLSv1_2` (or `TLSv1_3`) and pass `server_hostname` to `wrap_socket`.
Avoid: Calling `ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)` and then disabling `check_hostname` or setting `verify_mode = ssl.CERT_NONE`.
```python
import socket
import ssl

host = "example.com"
ctx = ssl.create_default_context()
ctx.minimum_version = ssl.TLSVersion.TLSv1_2

with socket.create_connection((host, 443), timeout=10.0) as sock:
    with ctx.wrap_socket(sock, server_hostname=host) as tls_sock:
        cert = tls_sock.getpeercert()
```
