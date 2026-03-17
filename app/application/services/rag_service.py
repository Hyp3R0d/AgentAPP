from __future__ import annotations

from sqlalchemy.orm import Session

from app.domain.schemas.responses import CitationResponse
from app.infrastructure.llm.client import get_llm_client
from app.infrastructure.llm.prompts import RAG_ANSWER_PROMPT
from app.infrastructure.llm.structured_output import RagAnswerResult, parse_json_to_model
from app.infrastructure.retrieval.retriever import KnowledgeRetriever


class RagService:
    def __init__(self, db: Session):
        self.db = db
        self.llm = get_llm_client()

    def answer(self, query: str) -> tuple[str, list[CitationResponse]]:
        rows = KnowledgeRetriever(self.db).retrieve(query=query).items
        context = [f"[{i+1}] {r.title} | {r.source} | {r.content}" for i, r in enumerate(rows)]
        llm_resp = self.llm.invoke(RAG_ANSWER_PROMPT, f"query={query}\ncontext=\n" + "\n".join(context))
        parsed = parse_json_to_model(
            llm_resp.text,
            RagAnswerResult,
            fallback=RagAnswerResult(answer="抱歉，我暂时无法从知识库确认该问题答案。", insufficient_evidence=True),
        )
        if not rows:
            parsed.answer = "未检索到相关知识，我不知道该问题的确定答案。"

        citations = [
            CitationResponse(
                doc_id=r.doc_id,
                source=r.source,
                title=r.title,
                chunk_id=r.chunk_id,
                score=float(r.score),
            )
            for r in rows
        ]
        return parsed.answer, citations
