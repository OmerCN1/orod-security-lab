+++
id = "ssl-modern-server-context"
title = "Configure TLS 1.2+ server sockets with PROTOCOL_TLS_SERVER"
cwe_ids = ["CWE-327"]
rule_ids = ["B502", "B503", "B504"]
libraries = []
sources = ["https://docs.python.org/3/library/ssl.html", "https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html"]
version = "Python 3.7+"
+++
When: Server code configures TLS using legacy protocol constants (`PROTOCOL_TLSv1`, `PROTOCOL_TLSv1_1`, `PROTOCOL_SSLv23`) or allows protocol downgrade below TLS 1.2.
Fix: Instantiate `ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)`, enforce `ctx.minimum_version = ssl.TLSVersion.TLSv1_2` (or `TLSv1_3`), and load the server certificate and private key with `load_cert_chain`. Wrap accepted client sockets using `ctx.wrap_socket(conn, server_side=True)`.
Avoid: Using `PROTOCOL_TLS` without setting `minimum_version`, or manually clearing protocol options in a way that re-enables TLS 1.0 or 1.1.
```python
import ssl

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.minimum_version = ssl.TLSVersion.TLSv1_2
ctx.load_cert_chain(certfile="/etc/ssl/server.crt", keyfile="/etc/ssl/server.key")
```
