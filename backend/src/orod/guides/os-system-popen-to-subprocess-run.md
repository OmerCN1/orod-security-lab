+++
id = "os-system-popen-to-subprocess-run"
title = "Replace os.system and os.popen with subprocess.run"
cwe_ids = ["CWE-78"]
rule_ids = ["B605"]
libraries = []
sources = ["https://docs.python.org/3/library/subprocess.html#replacing-os-system"]
version = "Python 3.7+"
+++
When: Code invokes external commands using os.system() or os.popen(), which always execute through the system shell.
Fix: Replace the call with subprocess.run() using a list of argument strings and shell=False (the default). Use capture_output=True and text=True when you previously read output from os.popen(). Check return codes with check=True instead of inspecting raw exit statuses.
Avoid: Swapping os.system(cmd) for subprocess.run(cmd, shell=True) preserves the exact same command injection vulnerability.
```python
import subprocess

def check_host(hostname: str) -> int:
    result = subprocess.run(
        ["/bin/ping", "-c", "1", "--", hostname],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode
```
