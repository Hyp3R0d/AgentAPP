from __future__ import annotations

from app.infrastructure.retrieval.vector_store import RetrievedChunk


class BaseReranker:
    def rerank(self, query: str, items: list[RetrievedChunk]) -> list[RetrievedChunk]:
        return items


class NoopReranker(BaseReranker):
    """Extension point for future cross-encoder / LLM reranking."""
