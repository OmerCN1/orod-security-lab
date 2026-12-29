+++
id = "requests-custom-ca-bundle"
title = "Verify internal certificates in requests with a CA bundle path"
cwe_ids = ["CWE-295"]
rule_ids = ["B501"]
libraries = ["requests"]
sources = ["https://requests.readthedocs.io/en/latest/user/advanced/"]
version = "any"
+++
When: Code passes `verify=False` to `requests.get`, `requests.post`, or `Session.verify` to bypass TLS errors from a private CA or corporate proxy.
Fix: Keep certificate verification enabled and pass the path to a PEM CA bundle file in `verify="/path/to/ca-bundle.pem"`, or configure the `REQUESTS_CA_BUNDLE` environment variable. For standard public HTTPS endpoints, omit `verify` so `requests` validates against its trusted CA bundle.
Avoid: Setting `verify=False` and suppressing `urllib3.disable_warnings()`, which disables both certificate chain and hostname checks and exposes traffic to interception.
```python
import os
import requests

ca_bundle = os.environ.get("INTERNAL_CA_BUNDLE", "/etc/ssl/certs/ca-certificates.crt")
response = requests.get(
    "https://internal.example.com/api",
    verify=ca_bundle,
    timeout=(5.0, 15.0),
)
response.raise_for_status()
```
