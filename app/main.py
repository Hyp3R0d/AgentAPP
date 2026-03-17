from __future__ import annotations

from fastapi import FastAPI

from app.api.v1 import api_v1_router
from app.infrastructure.config.settings import get_settings
from app.infrastructure.db.session import init_db
from app.infrastructure.observability.logger import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title="Enterprise Agent App",
        version="0.1.0",
        description="Single-agent enterprise app with RAG + tools + approval flow",
    )

    @app.on_event("startup")
    def _startup() -> None:
        init_db()

    app.include_router(api_v1_router)
    return app


app = create_app()
