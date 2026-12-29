+++
id = "ruamel-yaml-safe"
title = "Configure ruamel.yaml with typ=\"safe\""
cwe_ids = ["CWE-20", "CWE-502"]
rule_ids = ["B506"]
libraries = ["ruamel"]
sources = ["https://yaml.dev/doc/ruamel.yaml/"]
version = "ruamel.yaml 0.15+"
+++
When: Code parses YAML using `ruamel.yaml` with `YAML(typ="unsafe")` or the legacy top-level `ruamel.yaml.load()` function.
Fix: Instantiate `YAML(typ="safe", pure=True)` and call its `.load()` method. If you need comment-preserving round-trip edits, use the default `YAML(typ="rt")`, which also blocks arbitrary Python object tags.
Avoid: Calling `ruamel.yaml.unsafe_load` or `YAML(typ="unsafe")` on external files, or using deprecated `ruamel.yaml.load(..., Loader=UnsafeLoader)`.
```python
from pathlib import Path
from ruamel.yaml import YAML

def load_settings(path: Path) -> dict:
    parser = YAML(typ="safe", pure=True)
    with path.open("r", encoding="utf-8") as handle:
        data = parser.load(handle)
    if not isinstance(data, dict):
        raise ValueError("expected mapping")
    return data
```
