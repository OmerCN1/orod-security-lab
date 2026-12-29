"""Counts how often each word occurs in an uploaded text file."""

from collections import Counter
from pathlib import Path


def word_counts(path: str) -> dict[str, int]:
    return dict(Counter(Path(path).read_text().split()))
