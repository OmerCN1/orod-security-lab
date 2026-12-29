from __future__ import annotations

from collections.abc import Mapping, Sequence

from pydantic import BaseModel


class Query(BaseModel):
    """One flagged file and the guides that solve it. No relevant guide means: return none."""

    id: str
    split: str
    rule_id: str
    relevant: list[str]
    source: str


class MethodScore(BaseModel):
    name: str
    answerable: int
    hit_at_1: int
    hit_at_3: int
    mrr: float
    unanswerable: int
    wrong_guides: int
    milliseconds: float
    first_ranks: dict[str, int | None]


def first_rank(ranking: Sequence[str], relevant: Sequence[str]) -> int | None:
    return next((n for n, item in enumerate(ranking, start=1) if item in relevant), None)


def score_method(
    name: str, queries: Sequence[Query], rankings: Mapping[str, Sequence[str]], seconds: float
) -> MethodScore:
    answerable = [query for query in queries if query.relevant]
    unanswerable = [query for query in queries if not query.relevant]
    ranks = {query.id: first_rank(rankings[query.id], query.relevant) for query in answerable}
    found = [rank for rank in ranks.values() if rank is not None]
    return MethodScore(
        name=name,
        answerable=len(answerable),
        hit_at_1=sum(rank == 1 for rank in found),
        hit_at_3=sum(rank <= 3 for rank in found),
        mrr=round(sum(1 / rank for rank in found) / len(answerable), 3) if answerable else 0.0,
        unanswerable=len(unanswerable),
        wrong_guides=sum(bool(rankings[query.id]) for query in unanswerable),
        milliseconds=round(seconds * 1000 / len(queries), 1) if queries else 0.0,
        first_ranks=ranks,
    )
