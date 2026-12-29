import subprocess

MAX_LABEL = 200


def format_label(label):
    if len(label) > MAX_LABEL:
        raise ValueError("Label too long")
    command = "printf '%s' \"" + label + "\""
    runner = subprocess.run
    result = runner(command, **{"shell": True}, check=True, capture_output=True, text=True)
    return result.stdout


def format_batch(labels):
    return [format_label(label) for label in labels]


def manifest(labels):
    return "\n".join(format_batch(labels))


def label_limit():
    return MAX_LABEL
