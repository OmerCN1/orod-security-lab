"""Group collection settings for project membership."""

import ast


DEFAULT_GROUPS = frozenset({'readers'})


def parse_groups(expression):
    node = ast.parse(expression, mode='eval').body
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in ('set', 'frozenset'):
            raise ValueError('unsupported collection')
        if node.keywords or len(node.args) > 1:
            raise ValueError('unsupported arguments')
        value = ast.literal_eval(node.args[0]) if node.args else []
    else:
        value = ast.literal_eval(node)
    if not isinstance(value, (set, frozenset, tuple, list)):
        raise ValueError('expected group collection')
    if not all(isinstance(item, str) for item in value):
        raise ValueError('expected group names')
    return frozenset(value)


def effective_groups(expression):
    return DEFAULT_GROUPS | parse_groups(expression)


def group_label(expression):
    groups = sorted(parse_groups(expression))
    return ', '.join(groups)
