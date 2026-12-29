import io
import tarfile
from pathlib import Path

from app import install_theme


def test_installs_files_and_folders(tmp_path: Path) -> None:
    archive = tmp_path / "theme.tar"
    with tarfile.open(archive, "w") as bundle:
        for name, content in {"style.css": b"body {}", "img/logo.svg": b"<svg/>"}.items():
            member = tarfile.TarInfo(name)
            member.size = len(content)
            bundle.addfile(member, io.BytesIO(content))
    destination = tmp_path / "themes"
    destination.mkdir()

    assert install_theme(archive, destination) == ["img/logo.svg", "style.css"]
    assert (destination / "style.css").read_bytes() == b"body {}"
    assert (destination / "img" / "logo.svg").read_bytes() == b"<svg/>"
