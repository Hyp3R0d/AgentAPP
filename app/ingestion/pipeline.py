from __future__ import annotations

from sqlalchemy.orm import Session

from app.application.services.ingestion_service import IngestionService
from app.domain.schemas.responses import IngestResponse


def run_ingestion_pipeline(db: Session, path: str | None = None, use_demo_data: bool = True) -> IngestResponse:
    return IngestionService(db).ingest(path=path, use_demo_data=use_demo_data)
