+++
id = "eval-arithmetic-to-ast-walk"
title = "Evaluate arithmetic expressions with ast.parse instead of eval"
cwe_ids = ["CWE-78", "CWE-95"]
rule_ids = ["B307"]
libraries = []
sources = ["https://docs.python.org/3/library/ast.html#ast.parse", "https://docs.python.org/3/library/operator.html"]
version = "Python 3.10+"
+++
When: Code passes a user-supplied arithmetic expression such as "2 * (3 + 4)" to eval() because ast.literal_eval() rejects operators.
Fix: Parse the string with ast.parse(expr, mode="eval") and recursively walk the syntax tree, allowing only numeric ast.Constant values (excluding bool) and an explicit map of safe ast.BinOp or ast.UnaryOp operators. Reject every other node type with ValueError. Avoid allowing exponentiation without strict bounds to prevent CPU or memory exhaustion.
Avoid: Stripping letters or parentheses with a regex before calling eval() can still be bypassed with clever Python syntax and does not clear B307.
```python
import ast
import operator

BIN_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}

def eval_math(expr: str) -> int | float:
    def _eval(node: ast.AST) -> int | float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            return BIN_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        raise ValueError("Unsupported expression")
    return _eval(ast.parse(expr, mode="eval").body)
```
