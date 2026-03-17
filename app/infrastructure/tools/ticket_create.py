from __future__ import annotations

from sqlalchemy.orm import Session

from app.infrastructure.db.models import Ticket
from app.infrastructure.tools.base import ToolContext, ToolResult


class TicketCreateTool:
    name = "ticket_create"
    high_risk = True

    def __init__(self, db: Session):
        self.db = db

    def invoke(self, ctx: ToolContext, tool_input: dict) -> ToolResult:
        title = str(tool_input.get("title", "")).strip() or "Untitled Ticket"
        description = str(tool_input.get("description", "")).strip() or "N/A"
        priority = str(tool_input.get("priority", "medium")).strip() or "medium"

        ticket = Ticket(
            session_id=ctx.session_id,
            user_id=ctx.user_id,
            title=title,
            description=description,
            priority=priority,
            status="open",
            metadata_json={"trace_id": ctx.trace_id, "created_by_tool": True},
        )
        self.db.add(ticket)
        self.db.flush()

        return ToolResult(
            tool_name=self.name,
            success=True,
            output={
                "ticket_id": ticket.id,
                "title": title,
                "status": ticket.status,
                "priority": priority,
            },
            summary=f"工单已创建: {ticket.id}",
        )
