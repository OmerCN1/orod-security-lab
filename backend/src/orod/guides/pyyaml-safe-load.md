+++
id = "pyyaml-safe-load"
title = "Use yaml.safe_load instead of yaml.load in PyYAML"
cwe_ids = ["CWE-20", "CWE-502"]
rule_ids = ["B506"]
libraries = ["yaml"]
sources = ["https://pyyaml.org/wiki/PyYAMLDocumentation"]
version = "PyYAML 5.1+"
+++
When: Code parses YAML text or files with PyYAML's `yaml.load` or `yaml.load_all`, or passes `Loader`, `UnsafeLoader`, or `FullLoader`.
Fix: Replace `yaml.load` with `yaml.safe_load` and `yaml.load_all` with `yaml.safe_load_all`. These construct only standard YAML types (mappings, sequences, and scalars) and reject Python object tags.
Avoid: Passing `Loader=yaml.FullLoader` or `Loader=yaml.UnsafeLoader` to silence missing-Loader errors; `FullLoader` still permits unsafe object construction in older versions and is not recommended for untrusted input.
```python
from pathlib import Path
import yaml

def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError("expected mapping")
    return data
```
