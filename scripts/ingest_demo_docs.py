from __future__ import annotations

from pathlib import Path

from app.application.services.ingestion_service import IngestionService
from app.infrastructure.db.session import get_session_maker, init_db


def main() -> None:
    init_db()
    db = get_session_maker()()
    try:
        demo_path = str(Path("data/demo_docs"))
        result = IngestionService(db).ingest(path=demo_path, use_demo_data=False)
        db.commit()
        print(f"ingested from {demo_path}: docs={result.ingested_documents}, chunks={result.ingested_chunks}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
