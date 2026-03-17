from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class ApprovalDecision:
    task_id: str
    approved: bool
    decided_by: str
    comment: str | None = None
    decided_at: datetime | None = None


@dataclass(slots=True)
class ApprovalTaskView:
    id: str
    session_id: str
    user_id: str
    trace_id: str
    tool_name: str
    tool_input: dict[str, Any]
    reason: str
    status: str
    created_at: datetime
