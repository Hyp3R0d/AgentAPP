from __future__ import annotations

from app.application.services.approval_service import ApprovalService
from app.application.services.chat_service import ChatService
from app.application.services.ingestion_service import IngestionService
from app.domain.schemas.requests import ChatRequest
from app.infrastructure.db.session import get_session_maker, init_db


def main() -> None:
    init_db()
    db = get_session_maker()()
    try:
        ingest_result = IngestionService(db).ingest(path=None, use_demo_data=True)
        db.commit()
        print("[1] ingest:", ingest_result.model_dump())

        chat_service = ChatService(db)
        rag_resp = chat_service.handle_chat(
            ChatRequest(
                session_id="demo-session",
                user_id="demo-user",
                message="公司的报销审批时效是多久？",
                mode="rag",
            )
        )
        db.commit()
        print("[2] rag:", rag_resp.model_dump())

        agent_resp = chat_service.handle_chat(
            ChatRequest(
                session_id="demo-session",
                user_id="demo-user",
                message="请帮我创建一个工单：VPN无法连接",
                mode="agent",
            )
        )
        db.commit()
        print("[3] agent before approval:", agent_resp.model_dump())

        if agent_resp.approval_task_id:
            approval = ApprovalService(db)
            trace_id, final_answer = approval.approve_and_resume(agent_resp.approval_task_id, decided_by="admin")
            db.commit()
            print("[4] approved trace_id:", trace_id)
            print("[5] resumed answer:", final_answer)
    finally:
        db.close()


if __name__ == "__main__":
    main()
