from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.application.services.rag_service import RagService


@dataclass(slots=True)
class RagEvalCase:
    question: str
    expected_keyword: str


def run_basic_rag_eval(db: Session) -> dict:
    cases = [
        RagEvalCase(question="公司的报销审批时效是多久？", expected_keyword="2个工作日"),
        RagEvalCase(question="如何重置 VPN 密码？", expected_keyword="Service Desk"),
    ]

    service = RagService(db)
    passed = 0
    details: list[dict] = []
    for c in cases:
        answer, citations = service.answer(c.question)
        ok = c.expected_keyword.lower() in answer.lower() or len(citations) > 0
        passed += 1 if ok else 0
        details.append(
            {
                "question": c.question,
                "expected_keyword": c.expected_keyword,
                "answer": answer,
                "citation_count": len(citations),
                "passed": ok,
            }
        )
    return {"total": len(cases), "passed": passed, "details": details}
