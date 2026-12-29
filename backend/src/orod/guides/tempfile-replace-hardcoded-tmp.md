+++
id = "tempfile-replace-hardcoded-tmp"
title = "Replace hardcoded /tmp paths with tempfile.TemporaryDirectory"
cwe_ids = ["CWE-377"]
rule_ids = ["B108"]
libraries = []
sources = ["https://docs.python.org/3/library/tempfile.html"]
version = "any"
+++
When: Code reads or writes files under a predictable path in `/tmp`, `/var/tmp`, or `/dev/shm`.
Fix: Create an isolated, owner-only directory with `tempfile.TemporaryDirectory()` as a context manager and place scratch files inside it using `Path(tmpdir) / name`. Python respects system temp environment variables and cleans up the directory automatically on exit.
Avoid: Keeping a fixed filename inside `tempfile.gettempdir()` (such as `os.path.join(tempfile.gettempdir(), "app.lock")`), which remains predictable and vulnerable to symlink or pre-creation attacks in shared directories.
```python
from pathlib import Path
import tempfile

def process_in_scratch(data: bytes) -> bytes:
    with tempfile.TemporaryDirectory(prefix="work_") as tmpdir:
        work_file = Path(tmpdir) / "input.dat"
        work_file.write_bytes(data)
        return work_file.read_bytes()
```
