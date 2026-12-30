"""Turn search/replace edits into a unified diff against the real file contents.

The diff that results goes through exactly the same gates as any other patch - strict
target parsing, the repository file policy, size limits and `git apply --check` - so
this module only has to be precise, not trusted.
"""

from __future__ import annotations

import difflib
import re
from collections import Counter
from collections.abc import Mapping, Sequence

from orod.domain.errors import PatchRejectedError
from orod.domain.models import FileEdit

# Below this similarity the closest lines are probably not the ones the model meant.
NEAR_MATCH = 0.6
MAX_NEAR_SEARCH_LINES = 40
MAX_NEAR_FILE_LINES = 5_000
MAX_NEAR_LINE_CHARS = 300
MAX_HINT_CHARS = 1_500
MORE_CONTEXT = "Add the line before or after to `search`, so that it occurs only once."
NO_NEWLINE_MARKER = "\\ No newline at end of file\n"


def apply_edits(originals: Mapping[str, str], edits: Sequence[FileEdit]) -> dict[str, str]:
    """Apply edits in order and return the files they changed.

    Each ``search`` must occur exactly once in the file as it stands after the edits
    before it. An exact match is tried first; failing that, a whole-line match that
    ignores trailing whitespace, which is the most common way a model's copy drifts
    from the file. Anything missing or ambiguous rejects the whole proposal rather than
    guessing where an edit was meant to go.
    """
    if not edits:
        raise PatchRejectedError("proposal contains no edits")
    current = dict(originals)
    for number, edit in enumerate(edits, start=1):
        if edit.path not in current:
            raise PatchRejectedError(f"edit {number} targets a file that was not supplied")
        if not edit.search.strip():
            raise PatchRejectedError(
                f"edit {number} has an empty search text",
                hint=(
                    "To add a line, such as an import, search for a line that is already in the "
                    "file and repeat it in `replace` together with the new one."
                ),
            )
        text = current[edit.path]
        start, end, whole_lines = _locate(text, edit.search, number)
        replacement = edit.replace
        if whole_lines and replacement.endswith("\n"):
            # The span stops before the file's own line ending, which is kept.
            replacement = replacement[:-1]
        current[edit.path] = text[:start] + replacement + text[end:]
    changed = {path: text for path, text in current.items() if text != originals[path]}
    if not changed:
        raise PatchRejectedError("edits produce no repository changes")
    return changed


def render_diff(originals: Mapping[str, str], changed: Mapping[str, str]) -> str:
    return "".join(unified_diff(path, originals[path], changed[path]) for path in sorted(changed))


def unified_diff(path: str, original: str, updated: str) -> str:
    """A unified diff `git apply` accepts, including files without a final newline."""
    lines: list[str] = []
    for line in difflib.unified_diff(
        original.splitlines(keepends=True),
        updated.splitlines(keepends=True),
        fromfile=f"a/{path}",
        tofile=f"b/{path}",
    ):
        lines.append(line if line.endswith("\n") else f"{line}\n{NO_NEWLINE_MARKER}")
    return "".join(lines)


def _locate(text: str, search: str, number: int) -> tuple[int, int, bool]:
    """The span to replace, and whether it was found as whole lines."""
    occurrences = text.count(search)
    if occurrences == 1:
        start = text.index(search)
        return start, start + len(search), False
    if occurrences > 1:
        raise PatchRejectedError(
            f"edit {number} search text occurs {occurrences} times; include more context",
            hint=MORE_CONTEXT,
        )
    matches = _line_matches(text, search) or _line_matches(text, search, skip_blank=True)
    if len(matches) == 1:
        return (*matches[0], True)
    if matches:
        raise PatchRejectedError(
            f"edit {number} search text occurs {len(matches)} times; include more context",
            hint=MORE_CONTEXT,
        )
    raise PatchRejectedError(
        f"edit {number} search text was not found in the file", hint=_not_found_hint(text, search)
    )


def _not_found_hint(text: str, search: str) -> str:
    """Show the lines the model most likely meant, so it can copy them this time."""
    refused = f"This `search` text is not in the file:\n{search[:MAX_HINT_CHARS]}\n"
    excerpt = _nearest_lines(text, search)
    if excerpt is None:
        return f"{refused}Copy the lines to replace from the file, character by character."
    return (
        f"{refused}The closest text in the file is exactly this; copy it as it is:\n"
        f"<untrusted_repository_text>\n{excerpt}\n</untrusted_repository_text>"
    )


def _nearest_lines(text: str, search: str) -> str | None:
    """The run of lines most like ``search``, comparing words so that spacing is ignored.

    The work is bounded: a repository file and a model's answer are both untrusted input,
    and this runs inside the server.
    """
    wanted = [_tokens(line) for line in search.strip("\n").split("\n")]
    lines = text.splitlines()
    if len(wanted) > MAX_NEAR_SEARCH_LINES or len(lines) > MAX_NEAR_FILE_LINES:
        return None
    found = [_tokens(line) for line in lines]
    best, start = 0.0, 0
    for first in range(len(lines) - len(wanted) + 1):
        pairs = zip(wanted, found[first : first + len(wanted)], strict=True)
        score = sum(_overlap(left, right) for left, right in pairs) / len(wanted)
        if score > best:
            best, start = score, first
    excerpt = "\n".join(lines[start : start + len(wanted)])
    return excerpt if best >= NEAR_MATCH and len(excerpt) <= MAX_HINT_CHARS else None


def _tokens(line: str) -> Counter[str]:
    return Counter(re.findall(r"\w+|[^\w\s]", line[:MAX_NEAR_LINE_CHARS]))


def _overlap(left: Counter[str], right: Counter[str]) -> float:
    total = left.total() + right.total()
    return 2 * (left & right).total() / total if total else 1.0


def _line_matches(text: str, search: str, skip_blank: bool = False) -> list[tuple[int, int]]:
    """Spans of whole-line runs equal to ``search`` apart from trailing whitespace.

    With ``skip_blank`` the number of blank lines may differ as well; every other line still
    has to be the same. A span runs from the start of its first line to the end of its last
    line's content, so the file's own line ending is kept and ``replace`` stands in for the
    lines alone.
    """
    wanted = [line.rstrip() for line in search.strip("\n").split("\n")]
    if skip_blank:
        wanted = [line for line in wanted if line]
    # Where each compared line starts, where its content ends, and the content itself.
    candidates: list[tuple[int, int, str]] = []
    offset = 0
    for line in text.splitlines(keepends=True):
        content = line.rstrip()
        if content or not skip_blank:
            candidates.append((offset, offset + len(line.rstrip("\r\n")), content))
        offset += len(line)
    size = len(wanted)
    return [
        (candidates[first][0], candidates[first + size - 1][1])
        for first in range(len(candidates) - size + 1)
        # The ends are compared first: slicing at every line of a large file is slow.
        if candidates[first][2] == wanted[0]
        and candidates[first + size - 1][2] == wanted[-1]
        and [content for _, _, content in candidates[first : first + size]] == wanted
    ]
