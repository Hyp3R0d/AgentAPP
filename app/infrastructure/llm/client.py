from __future__ import annotations

import json
from dataclasses import dataclass

from app.infrastructure.config.settings import get_settings

try:
    from langchain_openai import ChatOpenAI
except Exception:  # pragma: no cover - optional import path for mock-only mode
    ChatOpenAI = None


@dataclass(slots=True)
class LLMResponse:
    text: str
    model: str


class BaseLLMClient:
    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        raise NotImplementedError


class MockLLMClient(BaseLLMClient):
    """Rule-based mock LLM for local demo without API keys."""

    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        p = user_prompt.lower()
        s = system_prompt.lower()

        if "intent classifier" in s:
            if any(k in p for k in ["ticket", "工单", "incident"]):
                intent = "ticket_create"
            elif any(k in p for k in ["webhook", "通知", "notify"]):
                intent = "webhook_notify"
            elif any(k in p for k in ["sql", "数据库", "query", "查询数据", "统计"]):
                intent = "sql_query"
            elif any(k in p for k in ["并且", "然后", "先", "再", "同时"]):
                intent = "complex_agent_task"
            else:
                intent = "knowledge_qa"
            return LLMResponse(text=json.dumps({"intent": intent, "reason": "mock classification"}), model="mock")

        if "you are a planner" in s:
            preferred = "knowledge_search"
            if "ticket" in p or "工单" in p:
                preferred = "ticket_create"
            elif "webhook" in p or "通知" in p:
                preferred = "webhook_notify"
            elif "sql" in p or "查询" in p:
                preferred = "sql_query"
            payload = {
                "goal": "Handle user request",
                "steps": ["Understand intent", "Use appropriate tool", "Summarize result"],
                "needs_retrieval": preferred == "knowledge_search",
                "preferred_tool": preferred,
            }
            return LLMResponse(text=json.dumps(payload), model="mock")

        if "select one tool" in s:
            tool = "knowledge_search"
            tool_input = {"query": user_prompt}
            risk = "low"
            if "ticket" in p or "工单" in p:
                tool = "ticket_create"
                tool_input = {
                    "title": "Auto-created ticket",
                    "description": user_prompt,
                    "priority": "medium",
                }
                risk = "high"
            elif "webhook" in p or "通知" in p:
                tool = "webhook_notify"
                tool_input = {"message": user_prompt, "channel": "ops"}
                risk = "high"
            elif "sql" in p or "查询" in p:
                tool = "sql_query"
                tool_input = {"sql": "SELECT id, title, status FROM tickets LIMIT 5"}
            payload = {
                "tool": tool,
                "tool_input": tool_input,
                "risk_level": risk,
                "reason": "mock tool selection",
            }
            return LLMResponse(text=json.dumps(payload), model="mock")

        if "sql safety checker" in s:
            sql = user_prompt.strip().strip("`")
            forbidden = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "replace", "merge"]
            lower_sql = sql.lower()
            safe = lower_sql.startswith("select") and not any(word in lower_sql for word in forbidden)
            reason = "ok" if safe else "Only read-only SELECT is allowed"
            payload = {"safe": safe, "reason": reason, "normalized_sql": sql}
            return LLMResponse(text=json.dumps(payload), model="mock")

        if "reliable enterprise assistant" in s:
            # Context-aware answer is handled by caller, mock just echoes a safe envelope.
            return LLMResponse(
                text=json.dumps(
                    {
                        "answer": "根据检索结果，我已整理关键信息，请参考引用来源。",
                        "confidence": "medium",
                        "insufficient_evidence": False,
                    }
                ),
                model="mock",
            )

        if "user-facing final response" in s:
            return LLMResponse(
                text=json.dumps({"answer": "任务已处理完成。", "summary": "已执行计划并汇总结果。"}),
                model="mock",
            )

        return LLMResponse(text=json.dumps({"answer": "mock response"}), model="mock")


class OpenAILLMClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str):
        if ChatOpenAI is None:
            raise RuntimeError("langchain-openai is not installed")
        self.client = ChatOpenAI(api_key=api_key, model=model, temperature=0)
        self.model = model

    def invoke(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        msg = self.client.invoke(
            [
                ("system", system_prompt),
                ("human", user_prompt),
            ]
        )
        return LLMResponse(text=str(msg.content), model=self.model)


def get_llm_client() -> BaseLLMClient:
    settings = get_settings()
    if settings.openai_api_key and not settings.is_mock_llm:
        return OpenAILLMClient(api_key=settings.openai_api_key, model=settings.openai_model)
    return MockLLMClient()
