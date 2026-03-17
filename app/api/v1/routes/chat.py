from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import auth_guard, get_db
from app.application.services.chat_service import ChatService
from app.domain.schemas.requests import ChatRequest
from app.domain.schemas.responses import ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db), _: str = Depends(auth_guard)) -> ChatResponse:
    service = ChatService(db)
    resp = service.handle_chat(req)
    db.commit()
    return resp
