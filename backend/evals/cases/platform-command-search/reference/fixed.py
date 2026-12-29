import platform


def system_name():
    return platform.system()


def platform_label():
    name = system_name()
    labels = {"Darwin": "macOS", "Linux": "Linux"}
    return labels.get(name, name)


def status_record():
    return {"system": system_name(), "ready": True}


def display_status():
    record = status_record()
    return record["system"] + ": ready"
