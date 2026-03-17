from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(slots=True)
class ToolContext:
    session_id: str
    user_id: str
    trace_id: str


@dataclass(slots=True)
class ToolResult:
    tool_name: str
    success: bool
    output: dict[str, Any] = field(default_factory=dict)
    summary: str = ""
    error: str | None = None


class Tool(Protocol):
    name: str
    high_risk: bool

    def invoke(self, ctx: ToolContext, tool_input: dict[str, Any]) -> ToolResult:
        ...
