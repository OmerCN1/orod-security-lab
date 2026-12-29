"""Which guides can apply to a finding, and how both are described to a model."""

from __future__ import annotations

import ast
from collections.abc import Collection, Iterable

from orod.domain.guides import FixGuide, cwe_number, imported_libraries
from orod.domain.models import Finding

MAX_QUERY_CODE_CHARS = 1_500
CONTEXT_LINES = 6


def guides_for(finding: Finding, guides: Iterable[FixGuide]) -> list[FixGuide]:
    """Guides written for the finding's rule, or for its weakness when no rule matches.

    The rule comes first because a CWE is too coarse: Bandit files both ``eval`` and a shell
    command under CWE-78.
    """
    guides = list(guides)
    by_rule = [guide for guide in guides if finding.rule_id in guide.rule_ids]
    if by_rule or finding.source == "bandit":
        return by_rule
    numbers = {cwe_number(value) for value in finding.cwe_ids} - {None}
    return [guide for guide in guides if numbers & {cwe_number(value) for value in guide.cwe_ids}]


def by_library(guides: Iterable[FixGuide], source: str) -> list[FixGuide]:
    """Guides for a library the file imports, then general ones, then the rest."""
    imported = imported_libraries(source)

    def distance(guide: FixGuide) -> int:
        if not guide.libraries:
            return 1
        return 0 if imported & set(guide.libraries) else 2

    return sorted(guides, key=distance)


def usable_guides(guides: Iterable[FixGuide], available: Collection[str]) -> list[FixGuide]:
    """Guides that need no library the repository lacks: the model may not add one."""
    return [guide for guide in guides if set(available).issuperset(guide.libraries)]


def flagged_code(source: str, line: int | None) -> str:
    """The function around the flagged line: the query is often built above the call."""
    lines = source.splitlines()
    if not line or line > len(lines):
        return source[:MAX_QUERY_CODE_CHARS]
    start, end = max(1, line - CONTEXT_LINES), min(len(lines), line + CONTEXT_LINES)
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        tree = None
    for node in ast.walk(tree) if tree else ():
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.lineno <= line <= (
            node.end_lineno or node.lineno
        ):
            # ``ast.walk`` goes outside in, so the innermost function is the last match.
            start, end = node.lineno, node.end_lineno or node.lineno
    # A long function is narrowed towards the flagged line, keeping more of what precedes it:
    # that is where the dangerous value is put together.
    size = sum(len(text) + 1 for text in lines[start - 1 : end])
    while size > MAX_QUERY_CODE_CHARS and start < end:
        if end - line >= (line - start) / 3:
            end -= 1
            size -= len(lines[end]) + 1
        else:
            size -= len(lines[start - 1]) + 1
            start += 1
    return "\n".join(lines[start - 1 : end])[:MAX_QUERY_CODE_CHARS]


def describe_finding(finding: Finding, source: str) -> str:
    imports = ", ".join(sorted(imported_libraries(source))) or "none"
    return f"{finding.title}\nImports: {imports}\n{flagged_code(source, finding.line)}"


def describe_guide(guide: FixGuide) -> str:
    """What a guide is searched by: the situation, not the fix or its example.

    A finding looks like the problem, not like its solution.
    """
    libraries = ", ".join(guide.libraries) or "standard library"
    return f"{guide.title}\nLibraries: {libraries}\n{guide.body.partition('Fix:')[0].strip()}"
