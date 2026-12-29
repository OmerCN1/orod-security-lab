+++
id = "shell-file-ops-to-pathlib-shutil"
title = "Replace shell file commands with pathlib and shutil"
cwe_ids = ["CWE-78"]
rule_ids = ["B602", "B605"]
libraries = []
sources = ["https://docs.python.org/3/library/shutil.html", "https://docs.python.org/3/library/pathlib.html"]
version = "any"
+++
When: Code invokes os.system() or subprocess with shell=True to run basic filesystem utilities such as `rm -rf`, `cp`, `mv`, `mkdir -p`, or `chmod`.
Fix: Replace the external command with Python standard library calls from `pathlib` and `shutil`, such as `shutil.rmtree()`, `shutil.copy2()`, `shutil.move()`, `Path.mkdir(parents=True, exist_ok=True)`, or `Path.chmod()`. This eliminates shell command injection, avoids spawning subprocesses, and improves cross-platform portability.
Avoid: Switching from `os.system("rm -rf ...")` to `subprocess.run(["/bin/rm", "-rf", path])` when stdlib filesystem APIs avoid external binaries and flag injection altogether.
```python
from pathlib import Path
import shutil

def reset_output_dir(src_file: Path, out_dir: Path) -> Path:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / src_file.name
    shutil.copy2(src_file, target)
    return target
```
