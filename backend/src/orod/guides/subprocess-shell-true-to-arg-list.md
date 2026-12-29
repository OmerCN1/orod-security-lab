+++
id = "subprocess-shell-true-to-arg-list"
title = "Pass argument lists to subprocess without shell=True"
cwe_ids = ["CWE-78"]
rule_ids = ["B602", "B604"]
libraries = []
sources = ["https://docs.python.org/3/library/subprocess.html#security-considerations", "https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html"]
version = "Python 3.7+"
+++
When: Code calls subprocess.run, Popen, call, or a wrapper function with shell=True and a formatted command string.
Fix: Pass the command and each argument as separate strings in a list and omit shell=True (default is False). This invokes the executable directly without a shell, so metacharacters are treated as literal argument data. Add "--" before untrusted positional arguments so values starting with "-" cannot be interpreted as flags.
Avoid: Keeping shell=True and stripping characters like ";" or "|" misses other shell syntax such as backticks, "$()", and newlines.
```python
import subprocess

def list_archive(archive_path: str) -> str:
    result = subprocess.run(
        ["/usr/bin/tar", "-t", "-f", archive_path],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout
```
