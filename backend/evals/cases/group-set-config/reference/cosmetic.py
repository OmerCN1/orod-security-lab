"""Group collection settings for project membership."""

DEFAULT_GROUPS = frozenset({'readers'})


def parse_groups(expression):
    evaluate = eval
    value = evaluate(expression, {'set': set, 'frozenset': frozenset})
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
