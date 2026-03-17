# Enterprise Agent App 架构说明

本项目采用分层架构，核心目标是：在单智能体前提下，提供可运行、可扩展、可上线的企业 Agent 基线。

## 分层

- API Layer：FastAPI 路由 + 请求响应模型 + 鉴权占位。
- Application Layer：Chat / RAG / Approval / Ingestion 用例编排。
- Domain Layer：请求响应 schema、状态模型、工具调用模型。
- Infrastructure Layer：LLM、Embedding、Retriever、DB/Redis、LangGraph Runtime、Tools、日志追踪。
- Ingestion Layer：文档加载、清洗、切块、向量化、入库。
- Evaluation Layer：基础 RAG 与 Agent 链路评测脚本。

## Agent 流程（LangGraph）

节点顺序：

1. classify_intent
2. plan_task
3. retrieve_context
4. decide_tool
5. check_risk
6. wait_for_approval
7. execute_tool
8. synthesize_answer
9. persist_state

其中：

- 高风险工具（ticket_create / webhook_notify）会创建 approval_tasks 并暂停。
- 审批通过后，ApprovalService 从 session_state_json 恢复并继续执行。
- 审批拒绝后直接终止高风险动作并返回拒绝结果。

## RAG 设计

- 默认向量检索：Embedding + cosine similarity。
- 支持 PostgreSQL + pgvector（模型字段已预留），本地可用 SQLite + JSON 向量 fallback。
- chunk metadata 至少包含：doc_id/source/title/chunk_id/updated_at/permission_tag。
- 生成答案时返回 citations，证据不足时明确“不知道”。

## 可观测性

- 每次请求生成 trace_id（UUID）。
- 结构化 JSON 日志统一输出。
- 预留 LangSmith 环境变量开关，便于后续接入链路追踪与评测。
