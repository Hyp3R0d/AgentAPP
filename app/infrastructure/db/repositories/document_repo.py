from __future__ import annotations

from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import Document, DocumentChunk


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_document(
        self,
        *,
        source: str,
        title: str,
        permission_tag: str = "public",
        metadata_json: dict[str, Any] | None = None,
    ) -> Document:
        document = Document(
            source=source,
            title=title,
            permission_tag=permission_tag,
            metadata_json=metadata_json or {},
        )
        self.db.add(document)
        self.db.flush()
        return document

    def add_chunk(
        self,
        *,
        document_id: str,
        chunk_id: str,
        content: str,
        source: str,
        title: str,
        permission_tag: str,
        token_count: int,
        metadata_json: dict[str, Any] | None,
        embedding: list[float] | None,
    ) -> DocumentChunk:
        chunk = DocumentChunk(
            document_id=document_id,
            chunk_id=chunk_id,
            content=content,
            source=source,
            title=title,
            permission_tag=permission_tag,
            token_count=token_count,
            metadata_json=metadata_json or {},
            embedding_json=embedding,
            embedding_vector=embedding,
        )
        self.db.add(chunk)
        self.db.flush()
        return chunk

    def list_chunks(self, permission_tag: str | None = None, limit: int = 1000) -> list[DocumentChunk]:
        stmt = select(DocumentChunk)
        if permission_tag:
            stmt = stmt.where(DocumentChunk.permission_tag == permission_tag)
        stmt = stmt.limit(limit)
        return list(self.db.scalars(stmt))

    def search_by_keyword(self, query: str, limit: int = 5) -> list[DocumentChunk]:
        pattern = f"%{query}%"
        stmt = (
            select(DocumentChunk)
            .where(DocumentChunk.content.ilike(pattern))
            .order_by(DocumentChunk.updated_at.desc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

    def delete_all(self) -> None:
        self.db.execute(delete(DocumentChunk))
        self.db.execute(delete(Document))
        self.db.commit()
