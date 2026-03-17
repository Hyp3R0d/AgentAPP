from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class ChatTurn:
    role: str
    content: str
    created_at: datetime
    trace_id: str | None = None
    step_summary: str | None = None


@dataclass(slots=True)
class SessionState:
    session_id: str
    user_id: str
    trace_id: str
    status: str = "active"
    state: dict[str, Any] = field(default_factory=dict)
