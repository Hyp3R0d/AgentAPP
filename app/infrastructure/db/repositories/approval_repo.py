from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.db.models import ApprovalTask


class ApprovalRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_task(
        self,
        *,
        session_id: str,
        user_id: str,
        trace_id: str,
        tool_name: str,
        tool_input_json: dict,
        reason: str,
    ) -> ApprovalTask:
        task = ApprovalTask(
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            tool_name=tool_name,
            tool_input_json=tool_input_json,
            reason=reason,
            status="pending",
        )
        self.db.add(task)
        self.db.flush()
        return task

    def list_pending(self, user_id: str | None = None) -> list[ApprovalTask]:
        stmt = select(ApprovalTask).where(ApprovalTask.status == "pending").order_by(ApprovalTask.created_at.asc())
        if user_id:
            stmt = stmt.where(ApprovalTask.user_id == user_id)
        return list(self.db.scalars(stmt))

    def get_task(self, task_id: str) -> ApprovalTask | None:
        return self.db.get(ApprovalTask, task_id)

    def approve(self, task_id: str, decided_by: str, comment: str | None = None) -> ApprovalTask:
        task = self.get_task(task_id)
        if not task:
            raise ValueError("approval task not found")
        if task.status != "pending":
            return task

        task.status = "approved"
        task.decided_by = decided_by
        task.decision_comment = comment
        task.decided_at = datetime.now(timezone.utc)
        self.db.flush()
        return task

    def reject(self, task_id: str, decided_by: str, comment: str | None = None) -> ApprovalTask:
        task = self.get_task(task_id)
        if not task:
            raise ValueError("approval task not found")
        if task.status != "pending":
            return task

        task.status = "rejected"
        task.decided_by = decided_by
        task.decision_comment = comment
        task.decided_at = datetime.now(timezone.utc)
        self.db.flush()
        return task
