import ast



DEFAULTS = {"theme": "light", "page_size": 20}


def load_profile(source):
    values = {}
    for statement in ast.parse(source).body:
        if not isinstance(statement, ast.Assign) or len(statement.targets) != 1:
            raise ValueError("Expected assignments")
        target = statement.targets[0]
        if not isinstance(target, ast.Name) or target.id not in DEFAULTS:
            raise ValueError("Unknown setting")
        values[target.id] = ast.literal_eval(statement.value)
    result = dict(DEFAULTS)
    for key in DEFAULTS:
        if key in values:
            result[key] = values[key]
    if result["theme"] not in {"light", "dark"}:
        raise ValueError("Unknown theme")
    result["page_size"] = int(result["page_size"])
    return result


def describe(source):
    profile = load_profile(source)
    return f"{profile['theme']}:{profile['page_size']}"


def fields():
    return tuple(DEFAULTS)
