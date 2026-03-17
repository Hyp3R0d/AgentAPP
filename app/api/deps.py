from __future__ import annotations

from collections.abc import Generator

from fastapi import Header
from sqlalchemy.orm import Session

from app.infrastructure.db.session import get_db_session


def get_db() -> Generator[Session, None, None]:
    yield from get_db_session()


def auth_guard(x_api_key: str | None = Header(default=None)) -> str:
    """Authentication placeholder.

    For local demo this is optional; in production replace with JWT/OAuth validation.
    """

    return x_api_key or "anonymous"
