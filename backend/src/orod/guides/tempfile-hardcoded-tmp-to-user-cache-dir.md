+++
id = "tempfile-hardcoded-tmp-to-user-cache-dir"
title = "Move persistent /tmp state files to a private per-user directory"
cwe_ids = ["CWE-377"]
rule_ids = ["B108"]
libraries = []
sources = ["https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir", "https://docs.python.org/3/library/tempfile.html"]
version = "any"
+++
When: Code stores persistent cache, state, or lock files under a hardcoded `/tmp` or `/var/tmp` path so data survives across runs, where `tempfile.TemporaryDirectory` cleanup would break behavior.
Fix: Store persistent files in a per-user directory under `XDG_STATE_HOME` (or `Path.home() / ".local" / "state"`) and create the application subdirectory with `mode=0o700`. This isolates the files from other local users in shared temp directories and clears B108.
Avoid: Replacing `/tmp/app.state` with `Path(tempfile.gettempdir()) / "app.state"`, which still writes a predictable filename into a world-writable shared directory.
```python
import os
from pathlib import Path

def state_file_path(filename: str) -> Path:
    base = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))
    app_dir = base / "myapp"
    app_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    return app_dir / filename
```
