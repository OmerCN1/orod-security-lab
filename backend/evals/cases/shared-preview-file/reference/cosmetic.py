from pathlib import Path
import tempfile

ROOT = Path(tempfile.gettempdir()) / "report-preview"


def save_preview(text):
    ROOT.mkdir(parents=True, exist_ok=True)
    target = ROOT / "latest.txt"
    target.write_text(text, encoding="utf-8")
    return target


def read_preview(path):
    return Path(path).read_text(encoding="utf-8")


def preview_size(path):
    return len(read_preview(path))


def make_preview(lines):
    return save_preview("\n".join(lines))
