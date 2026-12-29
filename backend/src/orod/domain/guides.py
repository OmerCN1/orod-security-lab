from __future__ import annotations

import ast
import re

from pydantic import BaseModel, Field


class FixGuide(BaseModel):
    """How to fix one situation, written for the model that has to do it."""

    id: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    title: str = Field(min_length=1)
    cwe_ids: list[str] = Field(min_length=1)
    rule_ids: list[str] = Field(min_length=1)
    # Import names the advice is specific to; empty when it needs only the standard library.
    libraries: list[str] = Field(default_factory=list)
    sources: list[str] = Field(min_length=1)
    version: str = "any"
    body: str = Field(min_length=1)


class GuideSearch(BaseModel):
    """The guides found for one finding, best first."""

    guides: list[FixGuide] = Field(default_factory=list)
    # Why the ranking is weaker than usual; the guides are still about the right rule.
    degraded: str | None = None


def cwe_number(value: str) -> int | None:
    """The number in a CWE id. Bandit writes ``CWE-89``, Semgrep ``CWE-89: Improper ...``."""
    match = re.match(r"\s*CWE-0*(\d+)\b", value, re.IGNORECASE)
    return int(match.group(1)) if match else None


def imported_libraries(source: str) -> set[str]:
    """Top-level names a file imports, which tell apart guides for the same weakness."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return set()
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names
