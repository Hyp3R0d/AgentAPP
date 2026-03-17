from __future__ import annotations

from sqlalchemy.orm import Session

from app.application.services.chat_service import ChatService
from app.domain.schemas.requests import ChatRequest


def run_basic_agent_eval(db: Session) -> dict:
    req = ChatRequest(
        session_id="eval-session-1",
        user_id="eval-user",
        message="请帮我创建一个工单：VPN无法连接",
        mode="agent",
    )
    resp = ChatService(db).handle_chat(req)
    return {
        "approval_required": resp.approval_required,
        "has_task_id": bool(resp.approval_task_id),
        "tool_calls": [x.model_dump() for x in resp.tool_calls],
        "answer": resp.answer,
    }
