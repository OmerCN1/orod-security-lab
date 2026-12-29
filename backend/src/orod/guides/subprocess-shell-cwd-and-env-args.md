+++
id = "subprocess-shell-cwd-and-env-args"
title = "Replace shell cd and env prefixes with subprocess cwd and env"
cwe_ids = ["CWE-78"]
rule_ids = ["B602", "B605"]
libraries = []
sources = ["https://docs.python.org/3/library/subprocess.html#subprocess.run"]
version = "Python 3.7+"
+++
When: Code uses os.system() or subprocess with shell=True to change directories (`cd dir && ...`) or set environment variables (`KEY=val cmd`) before running a command.
Fix: Pass an argument list to subprocess.run() without a shell, set the working directory via the `cwd` parameter, and pass a copied environment dictionary `{**os.environ, "KEY": val}` via `env`. Both values are handled directly by the OS without shell interpolation.
Avoid: Calling os.chdir() or mutating os.environ globally in a multi-threaded process, which introduces race conditions across concurrent tasks.
```python
import os
import subprocess

def run_build(project_dir: str, env_name: str) -> str:
    env = {**os.environ, "APP_ENV": env_name}
    result = subprocess.run(
        ["/usr/bin/make", "build"],
        cwd=project_dir,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout
```
