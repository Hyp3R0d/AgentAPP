# Enterprise Agent App

企业级单智能体应用基线工程（FastAPI + LangGraph + RAG + Tool Calling + Approval/HITL）。

## 特性

- **知识问答（RAG）**：文档导入、向量检索、引用返回、证据不足时拒绝编造。
- **Agent 执行**：意图识别、规划、工具选择、工具执行、结果综合。
- **工具体系**：`knowledge_search` / `sql_query` / `ticket_create` / `webhook_notify`。
- **审批流（HITL）**：高风险工具默认中断并等待审批；支持审批通过后恢复执行。
- **状态管理**：session/thread 级持久化，支持中断恢复。
- **可观测性**：trace_id、结构化日志、LangSmith 配置预留。
- **工程化**：Alembic migration、pytest、Dockerfile、docker-compose。

---

## 1. 环境要求

- Python 3.11+（本地也可先用 3.10 跑 demo，但推荐 3.11）
- PostgreSQL + pgvector（可选，默认可用 SQLite fallback）
- Redis（可选，内置内存 fallback）

---

## 2. 快速启动（本地）

### 2.1 安装依赖

```bash
python -m pip install -U pip
python -m pip install -e .[dev]
```

### 2.2 配置环境变量

复制 `.env.example` 为 `.env` 并按需修改：

```bash
cp .env.example .env
```

> Windows PowerShell:
>
> ```powershell
> Copy-Item .env.example .env
> ```

### 2.3 初始化数据库（可选：Alembic）

```bash
alembic upgrade head
```

如果本地没装 alembic CLI，也可直接启动服务由 `Base.metadata.create_all` 自动建表。

### 2.4 启动服务

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 3. Docker 一键启动

```bash
docker compose up --build
```

服务默认：

- API: `http://localhost:8000`
- Postgres: `localhost:5432`
- Redis: `localhost:6379`

---

## 4. Demo 最小可运行流程

### 4.1 命令行脚本演示（推荐）

```bash
python scripts/run_local_demo.py
```

会依次执行：

1. 导入 demo 文档
2. RAG 问答
3. Agent 高风险任务（触发审批）
4. 审批通过并恢复执行

### 4.2 手工 API 演示

见 `docs/api_examples.md`。

---

## 5. 测试

```bash
python -m pytest
```

当前测试覆盖：

1. 健康检查接口
2. 文档导入与检索
3. RAG 返回引用
4. Agent 高风险进入审批
5. 审批通过 / 拒绝流程
6. SQL 工具危险语句拦截

> 注意：若提示 `No module named pytest`，请先安装开发依赖：
>
> ```bash
> python -m pip install -e .[dev]
> ```

---

## 6. API 概览

- `GET /api/v1/health`
- `POST /api/v1/chat`
- `POST /api/v1/knowledge/ingest`
- `GET /api/v1/knowledge/search`
- `GET /api/v1/approval/pending`
- `POST /api/v1/approval/{task_id}/approve`
- `POST /api/v1/approval/{task_id}/reject`

`/api/v1/chat` 返回结构（核心字段）：

- `answer`
- `citations`
- `tool_calls`
- `approval_required`
- `approval_task_id`
- `trace_id`
- `session_id`

---

## 7. 关键设计说明

- **LLM/Embedding provider 可替换**：OpenAI + mock fallback。
- **RAG 支持 fallback**：无 API key 时依然可运行 demo。
- **审批恢复机制**：审批后从 `chat_sessions.session_state_json` 恢复图执行。
- **SQL 工具只读限制**：仅允许 SELECT，拦截写操作关键词。
- **高风险默认拦截**：`ticket_create` / `webhook_notify` 必须审批。

---

## 8. 后续扩展建议

1. 接入真实 LangSmith traces 与 evaluation dataset。
2. 将 VectorStore 检索切换为 pgvector 原生 ANN + hybrid search。
3. 增加 RBAC + 审批策略引擎（按 tool/user/team 维度）。
4. 增加异步任务队列（Celery/RQ）处理长耗时工具。
5. 将 mock webhook 替换为可审计通知网关。
