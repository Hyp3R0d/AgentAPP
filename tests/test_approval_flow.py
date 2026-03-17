from __future__ import annotations


def test_approval_approve_and_reject_flow(client):
    client.post("/api/v1/knowledge/ingest", json={"path": "data/demo_docs", "use_demo_data": False})

    # first request triggers approval
    resp = client.post(
        "/api/v1/chat",
        json={
            "session_id": "s-approval-1",
            "user_id": "u-approval",
            "message": "请帮我创建工单：邮箱无法登录",
            "mode": "agent",
        },
    )
    assert resp.status_code == 200
    task_id = resp.json()["approval_task_id"]
    assert task_id

    pending = client.get("/api/v1/approval/pending")
    assert pending.status_code == 200
    assert any(t["id"] == task_id for t in pending.json())

    approve = client.post(f"/api/v1/approval/{task_id}/approve", json={"decided_by": "admin", "comment": "ok"})
    assert approve.status_code == 200
    assert approve.json()["status"] == "approved"

    # second request create another pending then reject
    resp2 = client.post(
        "/api/v1/chat",
        json={
            "session_id": "s-approval-2",
            "user_id": "u-approval",
            "message": "请发送 webhook 通知到值班群",
            "mode": "agent",
        },
    )
    task_id2 = resp2.json()["approval_task_id"]
    assert task_id2

    reject = client.post(f"/api/v1/approval/{task_id2}/reject", json={"decided_by": "admin", "comment": "deny"})
    assert reject.status_code == 200
    assert reject.json()["status"] == "rejected"
