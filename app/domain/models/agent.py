from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ToolCallSummary:
    tool_name: str
    tool_input: dict[str, Any] = field(default_factory=dict)
    result_summary: str | None = None
    success: bool = True


@dataclass(slots=True)
class Citation:
    doc_id: str
    source: str
    title: str
    chunk_id: str
    score: float
