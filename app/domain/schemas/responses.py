from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CitationResponse(BaseModel):
    doc_id: str
    source: str
    title: str
    chunk_id: str
    score: float


class ToolCallResponse(BaseModel):
    tool_name: str
    tool_input: dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    result_summary: str | None = None


class ChatResponse(BaseModel):
    answer: str
    citations: list[CitationResponse] = Field(default_factory=list)
    tool_calls: list[ToolCallResponse] = Field(default_factory=list)
    approval_required: bool = False
    approval_task_id: str | None = None
    trace_id: str
    session_id: str


class KnowledgeSearchItem(BaseModel):
    doc_id: str
    chunk_id: str
    title: str
    source: str
    content_preview: str
    score: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    items: list[KnowledgeSearchItem]
    trace_id: str


class IngestResponse(BaseModel):
    ingested_documents: int
    ingested_chunks: int
    trace_id: str


class ApprovalTaskResponse(BaseModel):
    id: str
    session_id: str
    user_id: str
    trace_id: str
    tool_name: str
    tool_input: dict[str, Any]
    reason: str
    status: str
    created_at: datetime


class ApprovalDecisionResponse(BaseModel):
    task_id: str
    status: str
    trace_id: str


class HealthResponse(BaseModel):
    status: str = "ok"
    app_env: str
    mock_llm: bool
