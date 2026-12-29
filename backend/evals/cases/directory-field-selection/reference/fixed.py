import ast


DEFAULT_FIELDS = ("name", "team")


def select_fields(expression, record):
    node = ast.parse(expression, mode="eval").body
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "record":
        key = ast.literal_eval(node.slice)
        if not isinstance(key, str):
            raise ValueError("Expected a field name")
        selected = record[key]
    else:
        selected = ast.literal_eval(node)
    if isinstance(selected, str):
        selected = [selected]
    if not isinstance(selected, (list, tuple)):
        raise ValueError("Expected a field list")
    result = {}
    for key in selected:
        if key not in record:
            raise KeyError(key)
        result[key] = record[key]
    return result


def preview(expression, record):
    return ", ".join(str(value) for value in select_fields(expression, record).values())


def default_expression():
    return repr(list(DEFAULT_FIELDS))
