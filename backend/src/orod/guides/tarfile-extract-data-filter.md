+++
id = "tarfile-extract-data-filter"
title = "Pass filter=\"data\" to tarfile.extractall and extract"
cwe_ids = ["CWE-22"]
rule_ids = ["B202"]
libraries = []
sources = ["https://docs.python.org/3/library/tarfile.html#extraction-filters"]
version = "Python 3.12+"
+++
When: Code unpacks tar archives from external or user-supplied sources with `TarFile.extractall` or `TarFile.extract`.
Fix: Pass `filter="data"` to `extractall()` or `extract()`. On Python 3.12+, this blocks path traversal (`..`), absolute paths, symlinks or hardlinks pointing outside the target directory, device nodes, and dangerous permission bits.
Avoid: Checking only `member.name.startswith("/")` or `".."` in a custom loop, which misses symlinks that redirect later members outside the destination directory.
```python
from pathlib import Path
import tarfile

def unpack_archive(archive_path: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive_path, "r:*") as tar:
        tar.extractall(path=dest_dir, filter="data")
```
