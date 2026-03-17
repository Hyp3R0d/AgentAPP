from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import DocumentChunk


@dataclass(slots=True)
class RetrievedChunk:
    doc_id: str
    chunk_id: str
    title: str
    source: str
    content: str
    score: float
    metadata: dict


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    limit = min(len(a), len(b))
    dot = sum(a[i] * b[i] for i in range(limit))
    norm_a = sqrt(sum(v * v for v in a[:limit])) or 1e-9
    norm_b = sqrt(sum(v * v for v in b[:limit])) or 1e-9
    return dot / (norm_a * norm_b)


class VectorStore:
    """
    DB-backed retrieval with graceful fallback:
    - For PostgreSQL + pgvector, we still keep python similarity as default to avoid DB-specific SQL here.
    - For SQLite/mock mode, embedding_json is used for similarity scoring.
    """

    def __init__(self, db: Session):
        self.db = db

    def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int,
        permission_tag: str | None = None,
    ) -> list[RetrievedChunk]:
        stmt = select(DocumentChunk)
        if permission_tag:
            stmt = stmt.where(DocumentChunk.permission_tag == permission_tag)
        rows = list(self.db.scalars(stmt.limit(5000)))

        scored: list[RetrievedChunk] = []
        for row in rows:
            emb = row.embedding_json or row.embedding_vector
            if not emb:
                continue
            score = _cosine_similarity(query_embedding, list(emb))
            scored.append(
                RetrievedChunk(
                    doc_id=row.document_id,
                    chunk_id=row.chunk_id,
                    title=row.title,
                    source=row.source,
                    content=row.content,
                    score=score,
                    metadata=row.metadata_json or {},
                )
            )

        scored.sort(key=lambda x: x.score, reverse=True)
        return scored[:top_k]
