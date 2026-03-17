from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.infrastructure.config.settings import get_settings
from app.infrastructure.retrieval.embeddings import BaseEmbeddingClient, get_embedding_client
from app.infrastructure.retrieval.reranker import BaseReranker, NoopReranker
from app.infrastructure.retrieval.vector_store import RetrievedChunk, VectorStore


@dataclass(slots=True)
class RetrieverResult:
    items: list[RetrievedChunk]


class KnowledgeRetriever:
    def __init__(
        self,
        db: Session,
        embedding_client: BaseEmbeddingClient | None = None,
        reranker: BaseReranker | None = None,
    ):
        self.db = db
        self.settings = get_settings()
        self.embedding_client = embedding_client or get_embedding_client()
        self.vector_store = VectorStore(db)
        self.reranker = reranker or NoopReranker()

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        permission_tag: str | None = None,
    ) -> RetrieverResult:
        k = top_k or self.settings.default_top_k
        q_emb = self.embedding_client.embed_query(query)
        rows = self.vector_store.similarity_search(query_embedding=q_emb, top_k=k, permission_tag=permission_tag)
        reranked = self.reranker.rerank(query=query, items=rows)
        return RetrieverResult(items=reranked)
