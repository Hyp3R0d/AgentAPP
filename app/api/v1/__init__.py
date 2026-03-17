"""V1 API package."""

from fastapi import APIRouter

from app.api.v1.routes.approval import router as approval_router
from app.api.v1.routes.chat import router as chat_router
from app.api.v1.routes.health import router as health_router
from app.api.v1.routes.knowledge import router as knowledge_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health_router)
api_v1_router.include_router(chat_router)
api_v1_router.include_router(knowledge_router)
api_v1_router.include_router(approval_router)


