+++
id = "command-wildcard-glob-to-pathlib-and-terminator"
title = "Expand wildcards in Python and guard filenames with --"
cwe_ids = ["CWE-78"]
rule_ids = ["B609"]
libraries = []
sources = ["https://docs.python.org/3/library/pathlib.html#pathlib.Path.glob"]
version = "Python 3.5+"
+++
When: Code passes a wildcard such as "*" or "*.txt" to a shell command like tar, chmod, or chown.
Fix: Expand the pattern in Python using pathlib.Path.glob() and pass the resulting paths as a list to subprocess.run() without a shell. Place "--" before the expanded file paths (or pass resolved absolute paths) so filenames starting with "-" cannot be parsed as command options.
Avoid: Keeping the wildcard in a subprocess list without a shell breaks globbing, while enabling shell=True reintroduces both command injection and argument injection.
```python
from pathlib import Path
import subprocess

def archive_logs(log_dir: str, out_file: str) -> None:
    files = [str(p.resolve()) for p in Path(log_dir).glob("*.log")]
    if not files:
        return
    subprocess.run(
        ["/usr/bin/tar", "-czf", out_file, "--", *files],
        check=True,
    )
```
