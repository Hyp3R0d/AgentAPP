from __future__ import annotations

from app.infrastructure.db.session import get_session_maker
from app.infrastructure.tools.base import ToolContext
from app.infrastructure.tools.sql_query import SQLQueryTool


def test_agent_high_risk_goes_approval(client):
    client.post("/api/v1/knowledge/ingest", json={"path": "data/demo_docs", "use_demo_data": False})

    resp = client.post(
        "/api/v1/chat",
        json={
            "session_id": "s-agent-1",
            "user_id": "u-agent",
            "message": "请帮我创建一个工单：VPN无法连接",
            "mode": "agent",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["approval_required"] is True
    assert body["approval_task_id"]


def test_sql_query_blocks_dangerous_sql():
    db = get_session_maker()()
    try:
        tool = SQLQueryTool(db)
        ctx = ToolContext(session_id="s1", user_id="u1", trace_id="t1")
        result = tool.invoke(ctx, {"sql": "DELETE FROM tickets"})
        assert result.success is False
        assert "Unsafe SQL blocked" in (result.error or "")
    finally:
        db.close()
