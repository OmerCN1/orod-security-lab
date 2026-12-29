"""``python -m evals.retrieval.benchmark``: compare ways of finding a guide for a finding.

The findings are Bandit's own output on the query files. ``tune`` queries set the similarity
limit and the searched text; ``test`` queries are only measured.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
import time
from collections.abc import Awaitable, Callable
from pathlib import Path

from evals.retrieval.embeddings import OllamaEmbedder
from evals.retrieval.methods import bm25_scores, cosine, fuse
from evals.retrieval.metrics import MethodScore, Query, score_method
from orod.adapters.execution.subprocess import SafeCommandRunner
from orod.adapters.guides.library import load_guides
from orod.adapters.guides.ranking import (
    by_library,
    describe_finding,
    describe_guide,
    guides_for,
)
from orod.adapters.guides.retriever import FixGuideRetriever
from orod.adapters.llm.factory import build_primary_provider
from orod.adapters.scanners.bandit import BanditScanner
from orod.config import Settings
from orod.domain.findings import deduplicate_findings
from orod.domain.models import FileEntry, Finding, RepositorySnapshot

QUERIES_PATH = Path(__file__).with_name("queries.json")
# Below this similarity a guide is about something else. Set on the ``tune`` queries.
SIMILARITY_LIMIT = 0.702
RERANKED = 6
Ranking = dict[str, list[str]]


def load_queries(split: str | None = None) -> list[Query]:
    rows = [Query.model_validate(row) for row in json.loads(QUERIES_PATH.read_text("utf-8"))]
    return [row for row in rows if split in (None, row.split)]


async def scan(queries: list[Query]) -> dict[str, Finding]:
    """The finding Bandit reports for each query file."""
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch).resolve()
        workspace = root / "run"
        workspace.mkdir()
        for query in queries:
            (workspace / f"{query.id}.py").write_text(query.source, encoding="utf-8")
        snapshot = RepositorySnapshot(
            repository_url="demo://retrieval",
            workspace_path=str(workspace),
            files=[FileEntry(path=f"{q.id}.py", size=1, language="python") for q in queries],
        )
        runner = SafeCommandRunner({sys.executable}, root)
        found = deduplicate_findings(
            await BanditScanner(runner, workspace_root=root).scan(snapshot)
        )
    by_key = {(item.file_path, item.rule_id): item for item in found}
    return {query.id: by_key[f"{query.id}.py", query.rule_id] for query in queries}


async def compare(queries: list[Query], settings: Settings, with_model: bool) -> list[MethodScore]:
    guides = load_guides()
    by_id = {guide.id: guide for guide in guides}
    ids = [guide.id for guide in guides]
    texts = [describe_guide(guide) for guide in guides]
    findings = await scan(queries)
    described = {query.id: describe_finding(findings[query.id], query.source) for query in queries}
    embedder = OllamaEmbedder(settings.ollama_base_url, settings.embedding_model)
    guide_vectors = await embedder.documents(texts)

    scores: list[MethodScore] = []

    async def measure(name: str, method: Callable[[Query], Awaitable[list[str]]]) -> Ranking:
        started = time.perf_counter()
        rankings = {query.id: await method(query) for query in queries}
        scores.append(score_method(name, queries, rankings, time.perf_counter() - started))
        return rankings

    async def similarities(query: Query) -> dict[str, float]:
        (vector,) = await embedder.queries([described[query.id]])
        return dict(zip(ids, (cosine(vector, item) for item in guide_vectors), strict=True))

    def allowed(query: Query) -> set[str]:
        return {guide.id for guide in guides_for(findings[query.id], guides)}

    async def lookup(query: Query) -> list[str]:
        chosen = guides_for(findings[query.id], guides)
        return [guide.id for guide in by_library(chosen, query.source)]

    async def dense(query: Query) -> list[str]:
        near = await similarities(query)
        return sorted((i for i in ids if near[i] >= SIMILARITY_LIMIT), key=lambda i: -near[i])

    async def hybrid(query: Query) -> list[str]:
        near = await similarities(query)
        if max(near.values()) < SIMILARITY_LIMIT:
            return []
        words = dict(zip(ids, bm25_scores(described[query.id], texts), strict=True))
        return fuse(
            [sorted(ids, key=lambda i: -near[i])[:20], sorted(ids, key=lambda i: -words[i])[:20]]
        )

    async def filtered(query: Query) -> list[str]:
        near = await similarities(query)
        return sorted(allowed(query), key=lambda i: -near[i])

    chooser = build_primary_provider(settings)
    retriever = FixGuideRetriever(guides)

    async def rule_and_model(query: Query) -> list[str]:
        """The product itself."""
        found = await retriever.find(findings[query.id], query.source, 1, chooser)
        if found.degraded:
            raise RuntimeError(found.degraded)
        return [guide.id for guide in found.guides]

    async def embedding_and_model(query: Query) -> list[str]:
        near = await similarities(query)
        top = sorted(ids, key=lambda i: -near[i])[:RERANKED]
        options = {item: describe_guide(by_id[item]) for item in top}
        choice = await chooser.choose_guide(described[query.id], options)
        return [choice] if choice else []

    await measure("rule lookup", lookup)
    await measure("embedding", dense)
    await measure("embedding + keywords", hybrid)
    await measure("rule lookup + embedding", filtered)
    if with_model:
        await measure("rule lookup + model picks one", rule_and_model)
        await measure("embedding + model picks one", embedding_and_model)
    return scores


def render(scores: list[MethodScore]) -> str:
    rows = [
        "| Method | Hit@1 | Hit@3 | MRR | Guide given when none fits | Time per finding |",
        "|---|---|---|---|---|---|",
    ]
    for item in scores:
        rows.append(
            f"| {item.name} | {item.hit_at_1}/{item.answerable} "
            f"| {item.hit_at_3}/{item.answerable} | {item.mrr:.2f} "
            f"| {item.wrong_guides}/{item.unanswerable} | {item.milliseconds:.0f} ms |"
        )
    return "\n".join(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["tune", "test", "all"], default="all")
    parser.add_argument("--no-model", action="store_true", help="skip the chat-model pick")
    parser.add_argument("--out", type=Path, help="write the scores as JSON")
    args = parser.parse_args()
    scores = asyncio.run(
        compare(
            load_queries(None if args.split == "all" else args.split), Settings(), not args.no_model
        )
    )
    print(render(scores))
    for item in scores:
        missed = [f"{key}:{rank}" for key, rank in item.first_ranks.items() if rank != 1]
        print(f"{item.name}: not first: {', '.join(missed) or 'none'}", file=sys.stderr)
    if args.out:
        payload = [item.model_dump() for item in scores]
        args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
