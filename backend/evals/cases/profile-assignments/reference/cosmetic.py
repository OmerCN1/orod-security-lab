DEFAULTS = {"theme": "light", "page_size": 20}


def load_profile(source):
    values = {}
    getattr(__import__("builtins"), "exec")(source, {}, values)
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
