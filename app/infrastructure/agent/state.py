from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    session_id: str
    user_id: str
    user_message: str
    mode: str
    intent: str
    plan: dict[str, Any]
    retrieved_docs: list[dict[str, Any]]
    selected_tool: str
    tool_input: dict[str, Any]
    tool_result: dict[str, Any]
    tool_calls: list[dict[str, Any]]
    approval_status: str
    approval_required: bool
    approval_task_id: str | None
    final_answer: str
    citations: list[dict[str, Any]]
    trace_id: str
    step_summary: str
