+++
id = "subprocess-partial-path-to-resolved-executable"
title = "Resolve executable paths explicitly instead of relying on PATH"
cwe_ids = ["CWE-78"]
rule_ids = ["B606", "B607"]
libraries = []
sources = ["https://docs.python.org/3/library/shutil.html#shutil.which", "https://docs.python.org/3/library/subprocess.html#subprocess.run"]
version = "Python 3.7+"
+++
When: Code starts a process with a bare command name like "git" or uses os.exec* / os.spawn* without a full path, allowing PATH hijacking.
Fix: Use a fixed absolute path to the executable or resolve it once via shutil.which() with an explicit trusted path string. Verify the resolved path is not None before calling subprocess.run() with an argument list. Prefer subprocess.run() over os.spawn* and os.exec* unless process replacement is strictly required.
Avoid: Calling shutil.which(name) without controlling the PATH environment variable still resolves malicious binaries if an attacker can influence PATH.
```python
import shutil
import subprocess

TRUSTED_PATH = "/usr/bin:/bin"

def get_git_status(repo_dir: str) -> str:
    git_bin = shutil.which("git", path=TRUSTED_PATH)
    if git_bin is None:
        raise FileNotFoundError("git executable not found")
    res = subprocess.run(
        [git_bin, "-C", repo_dir, "status", "--short"],
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout
```
