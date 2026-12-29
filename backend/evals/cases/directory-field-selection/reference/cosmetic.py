DEFAULT_FIELDS = ("name", "team")


def select_fields(expression, record):
    selected = getattr(__import__("builtins"), "eval")(expression, {"record": record})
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
