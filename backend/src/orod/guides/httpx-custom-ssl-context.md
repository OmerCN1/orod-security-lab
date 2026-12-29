+++
id = "httpx-custom-ssl-context"
title = "Configure a verified SSLContext in httpx instead of verify=False"
cwe_ids = ["CWE-295"]
rule_ids = ["B501"]
libraries = ["httpx"]
sources = ["https://www.python-httpx.org/advanced/ssl/"]
version = "httpx 0.27+"
+++
When: Code initializes `httpx.Client(verify=False)` or `httpx.AsyncClient(verify=False)` when connecting to services using private or custom CAs.
Fix: Build an `ssl.SSLContext` with `ssl.create_default_context(cafile="/path/to/ca.pem")` and pass it to `verify=ctx` on the client. This preserves strict certificate chain and hostname verification while trusting only the intended CA.
Avoid: Disabling verification on a shared client or passing an unverified `SSLContext` with `check_hostname = False` and `verify_mode = ssl.CERT_NONE`.
```python
import ssl
import httpx

ctx = ssl.create_default_context(cafile="/etc/ssl/certs/internal-ca.pem")
with httpx.Client(verify=ctx, timeout=10.0) as client:
    response = client.get("https://internal.example.com/status")
    response.raise_for_status()
```
