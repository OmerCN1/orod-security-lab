import os


def write_banner(destination, message):
    destination = os.fspath(destination)
    if "\n" in message:
        raise ValueError("Expected one line")
    with open(destination, "w", encoding="utf-8") as stream:
        stream.write(message + "\n")
    return destination


def read_banner(destination):
    with open(destination, encoding="utf-8") as stream:
        return stream.read().rstrip("\n")


def publish_banner(destination, message):
    write_banner(destination, message)
    return read_banner(destination)
