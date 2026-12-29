from __future__ import annotations

import tomllib
from pathlib import Path

from pydantic import ValidationError

from orod.domain.guides import FixGuide

GUIDES_ROOT = Path(__file__).resolve().parents[2] / "guides"
FENCE = "+++\n"


class GuideFormatError(ValueError):
    """A shipped guide cannot be read; a broken library is a packaging error, not a miss."""


def load_guides(root: Path = GUIDES_ROOT) -> list[FixGuide]:
    return [_read(path) for path in sorted(root.glob("*.md"))]


def _read(path: Path) -> FixGuide:
    head, _, rest = path.read_text(encoding="utf-8").partition(FENCE)
    header, fence, body = rest.partition(FENCE)
    if head or not fence:
        raise GuideFormatError(f"{path.name}: expected a TOML header between +++ lines")
    try:
        guide = FixGuide.model_validate({**tomllib.loads(header), "body": body.strip()})
    except (tomllib.TOMLDecodeError, ValidationError) as exc:
        raise GuideFormatError(f"{path.name}: {exc}") from exc
    if guide.id != path.stem:
        raise GuideFormatError(f"{path.name}: id {guide.id!r} does not match the file name")
    if not all(url.startswith("https://") for url in guide.sources):
        raise GuideFormatError(f"{path.name}: sources must be https links")
    return guide
