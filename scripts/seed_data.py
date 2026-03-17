from __future__ import annotations

from app.application.services.ingestion_service import IngestionService
from app.infrastructure.db.session import get_session_maker, init_db


def main() -> None:
    init_db()
    db = get_session_maker()()
    try:
        result = IngestionService(db).ingest(path=None, use_demo_data=True)
        db.commit()
        print(f"seed complete: docs={result.ingested_documents}, chunks={result.ingested_chunks}, trace_id={result.trace_id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
