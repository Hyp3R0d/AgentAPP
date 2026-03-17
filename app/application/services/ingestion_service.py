from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.domain.schemas.responses import IngestResponse
from app.infrastructure.config.settings import get_settings
from app.infrastructure.db.repositories.document_repo import DocumentRepository
from app.infrastructure.observability.tracing import new_trace_id
from app.infrastructure.retrieval.embeddings import get_embedding_client
from app.ingestion.loaders.file_loader import FileLoader
from app.ingestion.processors.chunker import chunk_text
from app.ingestion.processors.cleaner import clean_text
from app.ingestion.processors.metadata import build_chunk_metadata


class IngestionService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.repo = DocumentRepository(db)
        self.loader = FileLoader()
        self.embedding_client = get_embedding_client()

    def ingest(self, path: str | None, use_demo_data: bool = True) -> IngestResponse:
        trace_id = new_trace_id()
        target = path
        if use_demo_data and not target:
            target = str(Path("data/demo_docs"))
        if not target:
            raise ValueError("path is required when use_demo_data is false")

        loaded = self.loader.load(target)
        ingested_docs = 0
        ingested_chunks = 0

        for source, text in loaded:
            cleaned = clean_text(text)
            if not cleaned:
                continue
            title = Path(source).name
            doc = self.repo.create_document(source=source, title=title, permission_tag="public")
            ingested_docs += 1

            chunks = chunk_text(cleaned, chunk_size=self.settings.chunk_size, chunk_overlap=self.settings.chunk_overlap)
            embeddings = self.embedding_client.embed_documents(chunks)

            for idx, (chunk, emb) in enumerate(zip(chunks, embeddings, strict=False)):
                chunk_id = f"{doc.id}-{idx}"
                metadata = build_chunk_metadata(
                    doc_id=doc.id,
                    source=source,
                    title=title,
                    chunk_id=chunk_id,
                    permission_tag="public",
                )
                self.repo.add_chunk(
                    document_id=doc.id,
                    chunk_id=chunk_id,
                    content=chunk,
                    source=source,
                    title=title,
                    permission_tag="public",
                    token_count=max(1, len(chunk.split())),
                    metadata_json=metadata,
                    embedding=emb,
                )
                ingested_chunks += 1

        return IngestResponse(ingested_documents=ingested_docs, ingested_chunks=ingested_chunks, trace_id=trace_id)
