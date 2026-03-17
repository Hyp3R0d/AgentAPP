from __future__ import annotations

from sqlalchemy.orm import Session

from app.infrastructure.retrieval.retriever import KnowledgeRetriever
from app.infrastructure.tools.base import ToolContext, ToolResult


class KnowledgeSearchTool:
    name = "knowledge_search"
    high_risk = False

    def __init__(self, db: Session):
        self.db = db

    def invoke(self, ctx: ToolContext, tool_input: dict) -> ToolResult:
        query = str(tool_input.get("query", "")).strip()
        if not query:
            return ToolResult(tool_name=self.name, success=False, error="query is required", summary="检索参数缺失")

        top_k = int(tool_input.get("top_k", 4))
        retriever = KnowledgeRetriever(self.db)
        rows = retriever.retrieve(query=query, top_k=top_k).items
        return ToolResult(
            tool_name=self.name,
            success=True,
            output={
                "items": [
                    {
                        "doc_id": r.doc_id,
                        "chunk_id": r.chunk_id,
                        "source": r.source,
                        "title": r.title,
                        "content": r.content,
                        "score": r.score,
                        "metadata": r.metadata,
                    }
                    for r in rows
                ]
            },
            summary=f"检索到 {len(rows)} 条知识片段",
        )
