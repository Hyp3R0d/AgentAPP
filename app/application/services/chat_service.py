from __future__ import annotations

from sqlalchemy.orm import Session

from app.application.services.rag_service import RagService
from app.domain.schemas.requests import ChatRequest
from app.domain.schemas.responses import ChatResponse, ToolCallResponse
from app.infrastructure.agent.graph import AgentGraphRuntime
from app.infrastructure.agent.state import AgentState
from app.infrastructure.db.repositories.session_repo import SessionRepository
from app.infrastructure.observability.tracing import new_trace_id


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.session_repo = SessionRepository(db)

    def _route_mode(self, mode: str, message: str) -> str:
        if mode in {"rag", "agent"}:
            return mode
        lowered = message.lower()
        if any(k in lowered for k in ["工单", "ticket", "webhook", "通知", "sql", "查询数据"]):
            return "agent"
        return "rag"

    def handle_chat(self, req: ChatRequest) -> ChatResponse:
        trace_id = new_trace_id()
        self.session_repo.get_or_create_session(req.session_id, req.user_id, trace_id=trace_id)
        self.session_repo.append_message(
            session_id=req.session_id,
            role="user",
            content=req.message,
            trace_id=trace_id,
        )

        effective_mode = self._route_mode(req.mode, req.message)
        if effective_mode == "rag":
            answer, citations = RagService(self.db).answer(req.message)
            self.session_repo.append_message(
                session_id=req.session_id,
                role="assistant",
                content=answer,
                trace_id=trace_id,
                step_summary="RAG answer",
            )
            return ChatResponse(
                answer=answer,
                citations=citations,
                tool_calls=[],
                approval_required=False,
                approval_task_id=None,
                trace_id=trace_id,
                session_id=req.session_id,
            )

        graph = AgentGraphRuntime(self.db)
        state: AgentState = {
            "session_id": req.session_id,
            "user_id": req.user_id,
            "user_message": req.message,
            "mode": req.mode,
            "trace_id": trace_id,
            "tool_calls": [],
        }
        out = graph.invoke(state)

        return ChatResponse(
            answer=out.get("final_answer", ""),
            citations=out.get("citations", []),
            tool_calls=[ToolCallResponse(**x) for x in out.get("tool_calls", [])],
            approval_required=bool(out.get("approval_required", False) and out.get("approval_status") == "pending"),
            approval_task_id=out.get("approval_task_id"),
            trace_id=trace_id,
            session_id=req.session_id,
        )
