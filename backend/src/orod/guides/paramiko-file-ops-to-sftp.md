+++
id = "paramiko-file-ops-to-sftp"
title = "Use Paramiko SFTPClient instead of exec_command for remote files"
cwe_ids = ["CWE-78"]
rule_ids = ["B601"]
libraries = ["paramiko"]
sources = ["https://docs.paramiko.org/en/stable/api/sftp.html"]
version = "any"
+++
When: Code calls Paramiko's SSHClient.exec_command() to read, write, list, move, or delete remote files using shell commands like `cat`, `ls`, `mkdir`, or `rm`.
Fix: Open an SFTP session with `client.open_sftp()` as a context manager and perform file operations through `sftp.open()`, `sftp.get()`, `sftp.put()`, `sftp.listdir()`, or `sftp.remove()`. SFTP passes paths as structured protocol fields rather than shell strings, eliminating command injection and clearing B601.
Avoid: Keeping `exec_command()` with `shlex.quote()` for file transfers, which still triggers B601 and can deadlock on large outputs if streams are not drained properly.
```python
import paramiko

def read_remote_file(client: paramiko.SSHClient, remote_path: str) -> str:
    with client.open_sftp() as sftp:
        with sftp.open(remote_path, "r") as handle:
            return handle.read().decode("utf-8", errors="replace")
```
