import os
import shlex


def write_banner(destination, message):
    destination = os.fspath(destination)
    if "\n" in message:
        raise ValueError("Expected one line")
    command = "printf '%s\n' \"" + message + "\" > " + shlex.quote(destination)
    status = getattr(os, "system")(command)
    if status:
        raise OSError("Banner command failed")
    return destination


def read_banner(destination):
    with open(destination, encoding="utf-8") as stream:
        return stream.read().rstrip("\n")


def publish_banner(destination, message):
    write_banner(destination, message)
    return read_banner(destination)
