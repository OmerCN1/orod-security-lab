"""Search methods that were measured and did not make it into the product."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable, Sequence


def cosine(left: Sequence[float], right: Sequence[float]) -> float:
    size = math.hypot(*left) * math.hypot(*right)
    return sum(a * b for a, b in zip(left, right, strict=True)) / size if size else 0.0


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z][a-z0-9]+", text.lower().replace("_", " "))


def bm25_scores(query: str, documents: Sequence[str]) -> list[float]:
    """Okapi BM25 with the usual constants."""
    k1, b = 1.5, 0.75
    counts = [Counter(_words(text)) for text in documents]
    lengths = [sum(count.values()) for count in counts]
    average = sum(lengths) / max(len(lengths), 1) or 1.0
    scores = [0.0] * len(documents)
    for word in set(_words(query)):
        containing = sum(1 for count in counts if word in count)
        if not containing:
            continue
        weight = math.log(1 + (len(documents) - containing + 0.5) / (containing + 0.5))
        for index, count in enumerate(counts):
            frequency = count[word]
            scores[index] += (
                weight
                * frequency
                * (k1 + 1)
                / (frequency + k1 * (1 - b + b * lengths[index] / average))
            )
    return scores


def fuse(rankings: Iterable[Sequence[str]], constant: int = 60) -> list[str]:
    """Reciprocal rank fusion of several orderings of ids."""
    scores: Counter[str] = Counter()
    for ranking in rankings:
        for position, identifier in enumerate(ranking, start=1):
            scores[identifier] += 1 / (constant + position)  # type: ignore[assignment]
    return [identifier for identifier, _ in sorted(scores.items(), key=lambda x: (-x[1], x[0]))]
