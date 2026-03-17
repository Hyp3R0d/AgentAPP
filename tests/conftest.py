from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.main import create_app
from app.infrastructure.config.settings import reset_settings_cache
from app.infrastructure.db import models
from app.infrastructure.db.session import init_db, reset_db_engine_cache
from app.infrastructure.db.session import get_session_maker


@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    os.environ["DATABASE_URL"] = "sqlite:///./test_agent_app.db"
    db_file = Path("test_agent_app.db")
    if db_file.exists():
        db_file.unlink()
    reset_settings_cache()
    reset_db_engine_cache()
    init_db()
    yield
    if db_file.exists():
        db_file.unlink()


@pytest.fixture(autouse=True)
def clear_tables() -> None:
    db = get_session_maker()()
    try:
        for table in [
            models.ApprovalTask,
            models.ChatMessage,
            models.ChatSession,
            models.Ticket,
            models.DocumentChunk,
            models.Document,
        ]:
            db.execute(delete(table))
        db.commit()
    finally:
        db.close()


@pytest.fixture()
def client() -> TestClient:
    app = create_app()
    return TestClient(app)
