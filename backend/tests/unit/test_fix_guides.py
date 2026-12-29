"""The guide library: how it is read, and the rules every shipped guide has to meet."""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from orod.adapters.guides.library import GUIDES_ROOT, GuideFormatError, load_guides
from orod.domain.guides import FixGuide, cwe_number, imported_libraries

GUIDE = """+++
id = "bind-values"
title = "Bind values"
cwe_ids = ["CWE-89"]
rule_ids = ["B608"]
libraries = ["sqlalchemy"]
sources = ["https://docs.example.org/bind"]
version = "2.0+"
+++
When: a value is formatted into SQL.
"""


def write(root: Path, text: str, name: str = "bind-values.md") -> Path:
    (root / name).write_text(text, encoding="utf-8")
    return root


def test_a_guide_file_is_read_with_its_metadata(tmp_path: Path) -> None:
    (guide,) = load_guides(write(tmp_path, GUIDE))

    assert guide == FixGuide(
        id="bind-values",
        title="Bind values",
        cwe_ids=["CWE-89"],
        rule_ids=["B608"],
        libraries=["sqlalchemy"],
        sources=["https://docs.example.org/bind"],
        version="2.0+",
        body="When: a value is formatted into SQL.",
    )


@pytest.mark.parametrize(
    "text",
    [
        "no header at all",
        GUIDE.replace('id = "bind-values"\n', ""),
        GUIDE.replace("https://", "http://"),
        GUIDE.replace('"bind-values"', '"another-name"'),
        GUIDE.replace("When: a value is formatted into SQL.\n", ""),
    ],
)
def test_a_malformed_guide_names_its_file(tmp_path: Path, text: str) -> None:
    with pytest.raises(GuideFormatError, match=r"bind-values\.md"):
        load_guides(write(tmp_path, text))


@pytest.mark.parametrize(
    ("text", "number"),
    [("CWE-89", 89), ("CWE-89: Improper Neutralization of ...", 89), ("cwe-022", 22), ("89", None)],
)
def test_scanners_write_cwe_ids_differently(text: str, number: int | None) -> None:
    assert cwe_number(text) == number


def test_imported_libraries_are_top_level_names() -> None:
    source = "import os.path\nfrom sqlalchemy.orm import Session\nfrom . import local\n"

    assert imported_libraries(source) == {"os", "sqlalchemy"}
    assert imported_libraries("def broken(:") == set()


GUIDES = load_guides()


def example(guide: FixGuide) -> str:
    blocks = re.findall(r"```python\n(.*?)```", guide.body, re.DOTALL)
    assert len(blocks) == 1, f"{guide.id} needs exactly one example"
    return str(blocks[0])


def test_the_library_is_not_empty_and_ids_are_unique() -> None:
    assert GUIDES
    assert len({guide.id for guide in GUIDES}) == len(GUIDES)


@pytest.mark.parametrize("guide", GUIDES, ids=lambda guide: guide.id)
def test_every_guide_is_complete_and_short(guide: FixGuide) -> None:
    ast.parse(example(guide))
    for part in ("When:", "Fix:", "Avoid:"):
        assert part in guide.body
    # Three guides have to fit in the prompt beside the source files.
    assert len(guide.body) <= 2_200


def test_no_example_triggers_the_rule_its_guide_fixes(tmp_path: Path) -> None:
    """OROD refuses a patch that leaves the finding, so such a guide could never help."""
    for guide in GUIDES:
        (tmp_path / f"{guide.id}.py").write_text(example(guide), encoding="utf-8")
    scan = subprocess.run(  # noqa: S603
        [sys.executable, "-I", "-m", "bandit", "-r", str(tmp_path), "-f", "json", "-q"],
        capture_output=True,
        text=True,
        check=False,
    )
    fired: dict[str, set[str]] = {}
    for item in json.loads(scan.stdout)["results"]:
        fired.setdefault(Path(item["filename"]).stem, set()).add(item["test_id"])

    leftovers = {
        guide.id: sorted(fired.get(guide.id, set()) & set(guide.rule_ids)) for guide in GUIDES
    }
    assert {key: rules for key, rules in leftovers.items() if rules} == {}


def test_the_shipped_guides_live_inside_the_package() -> None:
    assert GUIDES_ROOT.parent.name == "orod"
