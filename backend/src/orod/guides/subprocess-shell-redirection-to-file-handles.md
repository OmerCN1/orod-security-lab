+++
id = "subprocess-shell-redirection-to-file-handles"
title = "Replace shell I/O redirection with subprocess file handles"
cwe_ids = ["CWE-78"]
rule_ids = ["B602"]
libraries = []
sources = ["https://docs.python.org/3/library/subprocess.html#subprocess.run"]
version = "Python 3.5+"
+++
When: Code uses shell=True solely to redirect standard input, output, or error to files (such as `<`, `>`, or `2>&1`) or to pipe an in-memory string via `echo`.
Fix: Open the input and output files in Python using context managers and pass them directly to the `stdin` and `stdout` arguments of subprocess.run() with an argument list and shell=False. Pass `stderr=subprocess.STDOUT` to merge error output, or use `input=data` to feed in-memory strings or bytes without invoking a shell.
Avoid: Keeping shell=True and quoting filenames with shlex.quote() still leaves the call flagged by B602 and risks shell parsing bugs.
```python
from pathlib import Path
import subprocess

def sort_file(src: Path, dst: Path) -> None:
    with src.open("rb") as fin, dst.open("wb") as fout:
        subprocess.run(
            ["/usr/bin/sort"],
            stdin=fin,
            stdout=fout,
            stderr=subprocess.PIPE,
            check=True,
        )
```
