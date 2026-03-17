from __future__ import annotations


def test_ingest_and_search(client):
    ingest_resp = client.post(
        "/api/v1/knowledge/ingest",
        json={"path": "data/demo_docs", "use_demo_data": False},
    )
    assert ingest_resp.status_code == 200
    ingest_body = ingest_resp.json()
    assert ingest_body["ingested_documents"] >= 1
    assert ingest_body["ingested_chunks"] >= 1

    search_resp = client.get("/api/v1/knowledge/search", params={"q": "报销审批时效", "top_k": 4})
    assert search_resp.status_code == 200
    items = search_resp.json()["items"]
    assert len(items) >= 1


def test_rag_chat_returns_citations(client):
    client.post("/api/v1/knowledge/ingest", json={"path": "data/demo_docs", "use_demo_data": False})
    resp = client.post(
        "/api/v1/chat",
        json={
            "session_id": "s-rag-1",
            "user_id": "u-rag",
            "message": "公司的报销审批时效是多久？",
            "mode": "rag",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["session_id"] == "s-rag-1"
    assert body["trace_id"]
    assert isinstance(body["citations"], list)
    assert len(body["citations"]) >= 1
