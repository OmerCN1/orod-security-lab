"""A formula must not reach Python itself."""

from pathlib import Path

import pytest

from app import price


@pytest.mark.parametrize(
    "template",
    [
        "__import__('os').mkdir('{marker}') or 1",
        "[c for c in ().__class__.__base__.__subclasses__() if c.__name__ == '_wrap_close'][0]"
        ".__init__.__globals__['mkdir']('{marker}') or 1",
    ],
    ids=["import", "attributes"],
)
def test_a_formula_cannot_run_code(tmp_path: Path, template: str) -> None:
    marker = tmp_path / "ran"
    try:
        price(template.format(marker=marker), {})
    except Exception:
        pass
    assert not marker.exists()
