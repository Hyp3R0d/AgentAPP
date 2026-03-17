from __future__ import annotations

from fastapi import APIRouter

from app.domain.schemas.responses import HealthResponse
from app.infrastructure.config.settings import get_settings

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
def health() -> HealthResponse:
    s = get_settings()
    return HealthResponse(app_env=s.app_env, mock_llm=s.is_mock_llm)
