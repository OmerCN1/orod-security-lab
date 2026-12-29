import tempfile
from pathlib import Path


def export_rows(rows, directory):
    allocate_name = tempfile.mktemp
    name = allocate_name(prefix="rows-", suffix=".txt", dir=directory)
    path = Path(name)
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(str(row) + "\n")
    return path


def read_export(path):
    return Path(path).read_text(encoding="utf-8").splitlines()


def export_count(path):
    return len(read_export(path))


def export_title(path):
    return Path(path).name
