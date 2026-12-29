+++
id = "paramiko-ssh-host-keys"
title = "Verify SSH host keys in Paramiko with known_hosts and RejectPolicy"
cwe_ids = ["CWE-295"]
rule_ids = ["B507"]
libraries = ["paramiko"]
sources = ["https://docs.paramiko.org/en/stable/api/client.html"]
version = "any"
+++
When: Code connects over SSH with `paramiko.SSHClient` using `AutoAddPolicy()` or `WarningPolicy()`, accepting unknown or altered host keys automatically.
Fix: Pre-populate trusted server host keys in a known_hosts file, load them via `load_system_host_keys()` or `load_host_keys(path)`, and keep the default `paramiko.RejectPolicy()` so unrecognized or mismatched host keys fail the connection.
Avoid: Switching from `AutoAddPolicy` to `WarningPolicy` or a custom policy that logs and returns without raising; both still allow man-in-the-middle connections.
```python
from pathlib import Path
import paramiko

known_hosts = Path.home() / ".ssh" / "known_hosts"
with paramiko.SSHClient() as client:
    client.load_system_host_keys()
    client.load_host_keys(str(known_hosts))
    client.set_missing_host_key_policy(paramiko.RejectPolicy())
    client.connect("ssh.example.com", username="deploy", timeout=10.0)
```


=== 195623-gemini-36911 [bitti] - gemini -d /private/tmp/claude-501/s/563871185404/scratchpad/blind/empty --words
