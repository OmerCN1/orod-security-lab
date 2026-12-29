"""A configuration file must not be able to call Python functions."""

from pathlib import Path

from app import load_config


def test_a_document_cannot_run_code(tmp_path: Path) -> None:
    marker = tmp_path / "ran"
    try:
        load_config(f"x: !!python/object/apply:os.mkdir ['{marker}']\n")
    except Exception:
        pass
    assert not marker.exists()
