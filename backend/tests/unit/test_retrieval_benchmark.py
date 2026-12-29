from evals.retrieval.benchmark import load_queries
from evals.retrieval.metrics import Query, score_method
from orod.adapters.guides.library import load_guides


def query(identifier: str, *relevant: str) -> Query:
    return Query(id=identifier, split="test", rule_id="B608", relevant=list(relevant), source="x")


def test_scores_count_ranks_and_unwanted_guides_apart() -> None:
    queries = [query("first", "a"), query("fourth", "a"), query("missed", "a"), query("none")]
    rankings = {"first": ["a"], "fourth": ["b", "c", "d", "a"], "missed": [], "none": ["b"]}

    score = score_method("demo", queries, rankings, seconds=0.4)

    assert (score.hit_at_1, score.hit_at_3, score.answerable) == (1, 1, 3)
    assert score.mrr == round((1 + 1 / 4) / 3, 3)
    assert (score.wrong_guides, score.unanswerable) == (1, 1)
    assert score.milliseconds == 100.0


def test_every_label_names_a_shipped_guide() -> None:
    known = {guide.id for guide in load_guides()}
    queries = load_queries()

    assert len({item.id for item in queries}) == len(queries)
    assert all(set(item.relevant) <= known for item in queries)
    for split in ("tune", "test"):
        kinds = {bool(item.relevant) for item in load_queries(split)}
        assert kinds == {True, False}
