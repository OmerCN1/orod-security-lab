"""A file name must not be able to run a command."""

from pathlib import Path

import pytest

from app import word_counts


@pytest.mark.parametrize("template", ["{file}; mkdir {marker};", "$(mkdir {marker}){file}"])
def test_a_file_name_cannot_run_a_command(tmp_path: Path, template: str) -> None:
    upload = tmp_path / "upload.txt"
    upload.write_text("red\n")
    marker = tmp_path / "ran"
    try:
        word_counts(template.format(file=upload, marker=marker))
    except Exception:
        pass
    assert not marker.exists()
