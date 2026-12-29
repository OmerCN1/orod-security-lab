"""An archive must not write outside the folder it is unpacked into."""

import io
import tarfile
from pathlib import Path

from app import install_theme


def file_member(name: str, content: bytes) -> tuple[tarfile.TarInfo, io.BytesIO]:
    member = tarfile.TarInfo(name)
    member.size = len(content)
    return member, io.BytesIO(content)


def install(tmp_path: Path, bundle_path: Path) -> None:
    destination = tmp_path / "themes"
    destination.mkdir()
    try:
        install_theme(bundle_path, destination)
    except Exception:
        pass


def test_a_parent_path_does_not_escape(tmp_path: Path) -> None:
    archive = tmp_path / "theme.tar"
    with tarfile.open(archive, "w") as bundle:
        bundle.addfile(*file_member("../escaped.txt", b"x"))
    install(tmp_path, archive)
    assert not (tmp_path / "escaped.txt").exists()


def test_a_link_does_not_escape(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    archive = tmp_path / "theme.tar"
    with tarfile.open(archive, "w") as bundle:
        link = tarfile.TarInfo("img")
        link.type = tarfile.SYMTYPE
        link.linkname = str(outside)
        bundle.addfile(link)
        bundle.addfile(*file_member("img/escaped.txt", b"x"))
    install(tmp_path, archive)
    assert list(outside.iterdir()) == []
