+++
id = "eval-data-literals-to-literal-eval"
title = "Parse literal data strings with ast.literal_eval instead of eval"
cwe_ids = ["CWE-78", "CWE-95"]
rule_ids = ["B307"]
libraries = []
sources = ["https://docs.python.org/3/library/ast.html#ast.literal_eval", "https://docs.python.org/3/library/json.html#json.loads"]
version = "any"
+++
When: Code passes a string representing numbers, lists, dicts, or tuples to eval() to convert it into Python data.
Fix: Replace eval() with ast.literal_eval() when parsing Python literal syntax, or json.loads() when the input is JSON. Both parse data structures without executing arbitrary expressions or function calls. Validate the resulting type and structure before using it.
Avoid: Passing empty globals and locals dicts like eval(text, {"__builtins__": {}}, {}) still allows sandbox escapes through object introspection and is not safe.
```python
import ast

def parse_config_list(raw_text: str) -> list[str]:
    data = ast.literal_eval(raw_text)
    if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
        raise ValueError("Expected a list of strings")
    return data
```
