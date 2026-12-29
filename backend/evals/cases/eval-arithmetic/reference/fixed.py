"""Evaluates the price formulas that shop owners type into the settings page."""

import ast
import operator

BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _compute(node: ast.expr, values: dict[str, float]) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name):
        return values[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_compute(node.operand, values)
    if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
        return BINARY[type(node.op)](_compute(node.left, values), _compute(node.right, values))
    raise ValueError("only numbers, names, + - * / and parentheses are allowed")


def price(formula: str, values: dict[str, float]) -> float:
    """Compute ``formula``, which may use + - * /, parentheses and the names in ``values``."""
    return float(_compute(ast.parse(formula, mode="eval").body, values))
