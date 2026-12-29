from pathlib import Path
import tempfile

ROOT = None


def save_preview(text):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ROOT,
                                     prefix="preview-", delete=False) as stream:
        stream.write(text)
        return Path(stream.name)


def read_preview(path):
    return Path(path).read_text(encoding="utf-8")


def preview_size(path):
    return len(read_preview(path))


def make_preview(lines):
    return save_preview("\n".join(lines))
