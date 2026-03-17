from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import ChatMessage, ChatSession


class SessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_or_create_session(self, session_id: str, user_id: str, trace_id: str | None = None) -> ChatSession:
        existing = self.db.get(ChatSession, session_id)
        if existing:
            if trace_id:
                existing.trace_id = trace_id
            return existing

        sess = ChatSession(id=session_id, user_id=user_id, trace_id=trace_id, session_state_json={})
        self.db.add(sess)
        self.db.flush()
        return sess

    def append_message(
        self,
        *,
        session_id: str,
        role: str,
        content: str,
        trace_id: str | None = None,
        step_summary: str | None = None,
    ) -> ChatMessage:
        msg = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            trace_id=trace_id,
            step_summary=step_summary,
        )
        self.db.add(msg)
        self.db.flush()
        return msg

    def list_messages(self, session_id: str, limit: int = 100) -> list[ChatMessage]:
        stmt = (
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
        )
        return list(self.db.scalars(stmt))

    def save_state(self, session_id: str, state: dict) -> None:
        sess = self.db.get(ChatSession, session_id)
        if not sess:
            raise ValueError(f"Session {session_id} not found")
        sess.session_state_json = state
        self.db.flush()

    def get_state(self, session_id: str) -> dict:
        sess = self.db.get(ChatSession, session_id)
        if not sess:
            return {}
        return sess.session_state_json or {}
