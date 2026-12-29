"""Installs a theme that a user uploaded as a tar archive."""

import tarfile
from pathlib import Path


def install_theme(archive: Path, destination: Path) -> list[str]:
    """Unpack ``archive`` into ``destination`` and return the files it contained."""
    with tarfile.open(archive) as bundle:
        for member in bundle.getmembers():
            bundle.extract(member, destination)
        return sorted(member.name for member in bundle.getmembers() if member.isfile())
