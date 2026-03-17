# API 调用示例

默认地址：`http://localhost:8000`

## 1) 健康检查

```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

## 2) 导入知识库

```bash
curl -X POST "http://localhost:8000/api/v1/knowledge/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "path": "data/demo_docs",
    "use_demo_data": false
  }'
```

## 3) 知识检索

```bash
curl -G "http://localhost:8000/api/v1/knowledge/search" \
  --data-urlencode "q=报销审批时效" \
  --data-urlencode "top_k=4"
```

## 4) RAG 对话

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-s1",
    "user_id": "u001",
    "message": "公司的报销审批时效是多久？",
    "mode": "rag"
  }'
```

## 5) Agent 高风险任务（触发审批）

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-s2",
    "user_id": "u001",
    "message": "请帮我创建一个工单：VPN 无法连接",
    "mode": "agent"
  }'
```

返回中会包含：`approval_required=true` 和 `approval_task_id`。

## 6) 查询待审批

```bash
curl -X GET "http://localhost:8000/api/v1/approval/pending"
```

## 7) 审批通过

```bash
curl -X POST "http://localhost:8000/api/v1/approval/{task_id}/approve" \
  -H "Content-Type: application/json" \
  -d '{
    "decided_by": "admin",
    "comment": "approved"
  }'
```

## 8) 审批拒绝

```bash
curl -X POST "http://localhost:8000/api/v1/approval/{task_id}/reject" \
  -H "Content-Type: application/json" \
  -d '{
    "decided_by": "admin",
    "comment": "rejected"
  }'
```
