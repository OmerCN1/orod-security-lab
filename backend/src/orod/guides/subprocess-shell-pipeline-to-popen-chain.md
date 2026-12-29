+++
id = "subprocess-shell-pipeline-to-popen-chain"
title = "Replace shell pipelines with chained subprocess.Popen calls"
cwe_ids = ["CWE-78"]
rule_ids = ["B602"]
libraries = []
sources = ["https://docs.python.org/3/library/subprocess.html#replacing-shell-pipeline"]
version = "Python 3.7+"
+++
When: Code sets shell=True solely to connect two commands with a pipe ("|") or shell redirection.
Fix: Launch each process with subprocess.Popen using an argument list and connect the first process's stdout=subprocess.PIPE to the second process's stdin. Close the first stdout handle in the parent right after starting the second process so SIGPIPE propagates properly. Read output with communicate() and check both return codes.
Avoid: Splitting the command string with shlex.split() and passing "|" as an argument fails without a shell, which tempts developers to re-enable shell=True.
```python
import subprocess

def count_matches(pattern: str, file_path: str) -> str:
    with subprocess.Popen(
        ["/usr/bin/grep", "-F", "--", pattern, file_path],
        stdout=subprocess.PIPE,
    ) as p1:
        with subprocess.Popen(
            ["/usr/bin/wc", "-l"],
            stdin=p1.stdout,
            stdout=subprocess.PIPE,
            text=True,
        ) as p2:
            if p1.stdout:
                p1.stdout.close()
            out, _ = p2.communicate()
    if p1.returncode not in (0, 1) or p2.returncode != 0:
        raise RuntimeError("pipeline failed")
    return out.strip()
```
