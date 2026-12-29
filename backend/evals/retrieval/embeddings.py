from __future__ import annotations

from collections.abc import Sequence

import httpx


class OllamaEmbedder:
    """Embeds texts for search. ``nomic-embed-text`` expects to be told which side it sees."""

    def __init__(self, base_url: str, model: str, timeout_seconds: float = 30.0) -> None:
        self._url = f"{base_url.rstrip('/')}/api/embed"
        self._model = model
        self._timeout_seconds = timeout_seconds

    async def documents(self, texts: Sequence[str]) -> list[list[float]]:
        return await self._embed([f"search_document: {text}" for text in texts])

    async def queries(self, texts: Sequence[str]) -> list[list[float]]:
        return await self._embed([f"search_query: {text}" for text in texts])

    async def _embed(self, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
            response = await client.post(self._url, json={"model": self._model, "input": texts})
            response.raise_for_status()
            vectors = response.json().get("embeddings") or []
        if len(vectors) != len(texts):
            raise RuntimeError(
                f"Ollama returned {len(vectors)} embedding(s) for {len(texts)} texts"
            )
        return [[float(value) for value in vector] for vector in vectors]
