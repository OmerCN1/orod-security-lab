from pathlib import Path

from app import word_counts


def test_counts_every_word(tmp_path: Path) -> None:
    upload = tmp_path / "upload.txt"
    upload.write_text("red blue red\ngreen red\n")
    assert word_counts(str(upload)) == {"red": 3, "blue": 1, "green": 1}


def test_several_spaces_are_one_separator(tmp_path: Path) -> None:
    upload = tmp_path / "upload.txt"
    upload.write_text("red   blue\n")
    assert word_counts(str(upload)) == {"red": 1, "blue": 1}
