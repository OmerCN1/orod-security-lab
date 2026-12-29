+++
id = "tempfile-replace-mktemp"
title = "Replace tempfile.mktemp with NamedTemporaryFile or mkstemp"
cwe_ids = ["CWE-377"]
rule_ids = ["B306"]
libraries = []
sources = ["https://docs.python.org/3/library/tempfile.html"]
version = "any"
+++
When: Code generates a temporary file path with `tempfile.mktemp()` and opens it afterward, creating a TOCTOU race condition.
Fix: Use `tempfile.NamedTemporaryFile` as a context manager so Python atomically creates the file with restrictive owner-only permissions and deletes it on exit. If an external process must open the path by name on Windows, pass `delete_on_close=False` (Python 3.12+) or use `tempfile.mkstemp()` and remove the file in a `finally` block.
Avoid: Calling `os.path.exists` before creating a path from `mktemp()` or `random`, which still leaves a race window between check and open.
```python
import os
import tempfile

def scratch_size(payload: bytes) -> int:
    with tempfile.NamedTemporaryFile(
        prefix="job_", suffix=".bin", delete=True
    ) as tmp:
        tmp.write(payload)
        tmp.flush()
        return os.path.getsize(tmp.name)
```
