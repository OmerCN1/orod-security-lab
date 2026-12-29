+++
id = "exec-eval-dynamic-dispatch-to-mapping"
title = "Replace exec or eval dynamic dispatch with explicit mappings"
cwe_ids = ["CWE-78", "CWE-95"]
rule_ids = ["B102", "B307"]
libraries = []
sources = ["https://docs.python.org/3/library/operator.html", "https://docs.python.org/3/library/functions.html#exec"]
version = "any"
+++
When: Code uses exec() or eval() to select a function, operator, attribute, or module dynamically by name.
Fix: Map allowed string keys directly to callables in a dictionary and look up the requested name there. Reject unknown keys with a ValueError instead of compiling or executing strings. For arithmetic, pair an operator dictionary with parsed operands rather than evaluating expressions.
Avoid: Checking the input with a regex or blocklist before calling exec() or eval() misses alternative syntax and still permits code execution.
```python
import operator

OPS = {
    "add": operator.add,
    "sub": operator.sub,
    "mul": operator.mul,
}

def apply_op(name: str, left: float, right: float) -> float:
    func = OPS.get(name)
    if func is None:
        raise ValueError(f"Unsupported operation: {name}")
    return func(left, right)
```
