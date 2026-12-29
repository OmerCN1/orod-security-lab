"""Evaluates the price formulas that shop owners type into the settings page."""


def price(formula: str, values: dict[str, float]) -> float:
    """Compute ``formula``, which may use + - * /, parentheses and the names in ``values``."""
    return float(eval(formula, {}, values))
