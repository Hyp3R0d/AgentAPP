from __future__ import annotations

from sqlalchemy.orm import Session

from app.domain.schemas.responses import ApprovalTaskResponse
from app.infrastructure.agent.graph import AgentGraphRuntime
from app.infrastructure.db.repositories.approval_repo import ApprovalRepository
from app.infrastructure.db.repositories.session_repo import SessionRepository


class ApprovalService:
    def __init__(self, db: Session):
        self.db = db
        self.approval_repo = ApprovalRepository(db)
        self.session_repo = SessionRepository(db)

    def list_pending(self, user_id: str | None = None) -> list[ApprovalTaskResponse]:
        rows = self.approval_repo.list_pending(user_id=user_id)
        return [
            ApprovalTaskResponse(
                id=r.id,
                session_id=r.session_id,
                user_id=r.user_id,
                trace_id=r.trace_id,
                tool_name=r.tool_name,
                tool_input=r.tool_input_json,
                reason=r.reason,
                status=r.status,
                created_at=r.created_at,
            )
            for r in rows
        ]

    def approve_and_resume(self, task_id: str, decided_by: str, comment: str | None = None) -> tuple[str, str]:
        task = self.approval_repo.approve(task_id, decided_by, comment)
        state = self.session_repo.get_state(task.session_id)
        if not state:
            return task.trace_id, "approved_no_state"

        # Resume graph execution from persisted state
        state["approval_status"] = "approved"
        state["approval_required"] = True
        out = AgentGraphRuntime(self.db).invoke(state)
        self.db.flush()
        return task.trace_id, out.get("final_answer", "")

    def reject(self, task_id: str, decided_by: str, comment: str | None = None) -> str:
        task = self.approval_repo.reject(task_id, decided_by, comment)
        state = self.session_repo.get_state(task.session_id)
        if state:
            state["approval_status"] = "rejected"
            state["approval_required"] = True
            AgentGraphRuntime(self.db).invoke(state)
        return task.trace_id
