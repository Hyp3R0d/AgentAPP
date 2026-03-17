from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Conversation/session identifier")
    user_id: str = Field(..., description="Business user identifier")
    message: str = Field(..., min_length=1)
    mode: str = Field(default="auto", pattern="^(auto|rag|agent)$")


class KnowledgeIngestRequest(BaseModel):
    path: str | None = Field(default=None, description="A file path or directory path")
    use_demo_data: bool = True


class ApprovalDecisionRequest(BaseModel):
    decided_by: str = Field(..., description="Approver id")
    comment: str | None = None
