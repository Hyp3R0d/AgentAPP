from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import auth_guard, get_db
from app.application.services.ingestion_service import IngestionService
from app.infrastructure.observability.tracing import new_trace_id
from app.domain.schemas.requests import KnowledgeIngestRequest
from app.domain.schemas.responses import IngestResponse, KnowledgeSearchItem, KnowledgeSearchResponse
from app.infrastructure.retrieval.retriever import KnowledgeRetriever

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/ingest", response_model=IngestResponse)
def ingest_knowledge(
    req: KnowledgeIngestRequest,
    db: Session = Depends(get_db),
    _: str = Depends(auth_guard),
) -> IngestResponse:
    service = IngestionService(db)
    resp = service.ingest(path=req.path, use_demo_data=req.use_demo_data)
    db.commit()
    return resp


@router.get("/search", response_model=KnowledgeSearchResponse)
def search_knowledge(
    q: str = Query(..., min_length=1),
    top_k: int = Query(default=4, ge=1, le=20),
    db: Session = Depends(get_db),
    _: str = Depends(auth_guard),
) -> KnowledgeSearchResponse:
    trace_id = new_trace_id()
    rows = KnowledgeRetriever(db).retrieve(query=q, top_k=top_k).items
    return KnowledgeSearchResponse(
        query=q,
        items=[
            KnowledgeSearchItem(
                doc_id=r.doc_id,
                chunk_id=r.chunk_id,
                title=r.title,
                source=r.source,
                content_preview=r.content[:240],
                score=float(r.score),
            )
            for r in rows
        ],
        trace_id=trace_id,
    )
