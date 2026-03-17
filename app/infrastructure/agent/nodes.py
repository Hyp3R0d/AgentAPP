from __future__ import annotations

from sqlalchemy.orm import Session

from app.infrastructure.agent.guards import is_high_risk_tool
from app.infrastructure.agent.planner import AgentPlanner
from app.infrastructure.agent.state import AgentState
from app.infrastructure.db.repositories.approval_repo import ApprovalRepository
from app.infrastructure.db.repositories.session_repo import SessionRepository
from app.infrastructure.llm.client import BaseLLMClient
from app.infrastructure.llm.prompts import FINAL_ANSWER_PROMPT
from app.infrastructure.llm.structured_output import FinalAnswerResult, parse_json_to_model
from app.infrastructure.retrieval.retriever import KnowledgeRetriever
from app.infrastructure.tools.base import ToolContext
from app.infrastructure.tools.knowledge_search import KnowledgeSearchTool
from app.infrastructure.tools.sql_query import SQLQueryTool
from app.infrastructure.tools.ticket_create import TicketCreateTool
from app.infrastructure.tools.webhook_notify import WebhookNotifyTool


def build_tools(db: Session):
    return {
        "knowledge_search": KnowledgeSearchTool(db),
        "sql_query": SQLQueryTool(db),
        "ticket_create": TicketCreateTool(db),
        "webhook_notify": WebhookNotifyTool(),
    }


class AgentNodeFactory:
    def __init__(self, db: Session, llm: BaseLLMClient):
        self.db = db
        self.llm = llm
        self.planner = AgentPlanner(llm)
        self.tools = build_tools(db)
        self.approval_repo = ApprovalRepository(db)
        self.session_repo = SessionRepository(db)

    def classify_intent(self, state: AgentState) -> AgentState:
        if state.get("intent"):
            return state
        result = self.planner.classify_intent(state["user_message"])
        state["intent"] = result.intent
        return state

    def plan_task(self, state: AgentState) -> AgentState:
        if state.get("plan"):
            return state
        plan = self.planner.plan_task(state["user_message"])
        state["plan"] = plan.model_dump()
        return state

    def retrieve_context(self, state: AgentState) -> AgentState:
        query = state["user_message"]
        rows = KnowledgeRetriever(self.db).retrieve(query=query).items
        state["retrieved_docs"] = [
            {
                "doc_id": r.doc_id,
                "chunk_id": r.chunk_id,
                "title": r.title,
                "source": r.source,
                "content": r.content,
                "score": r.score,
            }
            for r in rows
        ]
        return state

    def decide_tool(self, state: AgentState) -> AgentState:
        if state.get("selected_tool"):
            return state
        selected = self.planner.select_tool(state["user_message"])
        state["selected_tool"] = selected.tool
        state["tool_input"] = selected.tool_input
        return state

    def check_risk(self, state: AgentState) -> AgentState:
        tool_name = state.get("selected_tool", "")
        if not tool_name or not is_high_risk_tool(tool_name):
            state["approval_required"] = False
            state["approval_status"] = "not_required"
            return state

        state["approval_required"] = True
        existing_task_id = state.get("approval_task_id")
        if existing_task_id:
            task = self.approval_repo.get_task(existing_task_id)
            if task:
                state["approval_status"] = task.status
                return state

        task = self.approval_repo.create_task(
            session_id=state["session_id"],
            user_id=state["user_id"],
            trace_id=state["trace_id"],
            tool_name=tool_name,
            tool_input_json=state.get("tool_input", {}),
            reason=f"Tool {tool_name} is high risk and needs approval",
        )
        state["approval_task_id"] = task.id
        state["approval_status"] = task.status
        return state

    def wait_for_approval(self, state: AgentState) -> AgentState:
        if not state.get("approval_required"):
            return state
        task_id = state.get("approval_task_id")
        if not task_id:
            state["approval_status"] = "pending"
            return state
        task = self.approval_repo.get_task(task_id)
        state["approval_status"] = task.status if task else "pending"
        return state

    def execute_tool(self, state: AgentState) -> AgentState:
        tool_name = state.get("selected_tool")
        if not tool_name or tool_name == "none":
            return state
        if state.get("approval_required") and state.get("approval_status") != "approved":
            return state

        tool = self.tools.get(tool_name)
        if not tool:
            state["tool_result"] = {"success": False, "error": f"Tool not found: {tool_name}"}
            return state

        ctx = ToolContext(session_id=state["session_id"], user_id=state["user_id"], trace_id=state["trace_id"])
        result = tool.invoke(ctx, state.get("tool_input", {}))
        state["tool_result"] = {
            "tool_name": result.tool_name,
            "success": result.success,
            "output": result.output,
            "summary": result.summary,
            "error": result.error,
        }
        state.setdefault("tool_calls", []).append(
            {
                "tool_name": result.tool_name,
                "tool_input": state.get("tool_input", {}),
                "success": result.success,
                "result_summary": result.summary,
            }
        )
        return state

    def synthesize_answer(self, state: AgentState) -> AgentState:
        if state.get("approval_required") and state.get("approval_status") == "pending":
            state["final_answer"] = "检测到高风险操作，任务已暂停，等待审批。"
            return state
        if state.get("approval_required") and state.get("approval_status") == "rejected":
            state["final_answer"] = "审批被拒绝，本次高风险操作未执行。"
            return state

        tool_result = state.get("tool_result", {})
        docs = state.get("retrieved_docs", [])
        prompt_input = (
            f"user_message={state.get('user_message')}\n"
            f"tool_result={tool_result}\n"
            f"retrieved_docs={docs[:3]}"
        )
        llm_resp = self.llm.invoke(FINAL_ANSWER_PROMPT, prompt_input)
        final = parse_json_to_model(
            llm_resp.text,
            FinalAnswerResult,
            fallback=FinalAnswerResult(answer="任务已完成（fallback）", summary="fallback"),
        )

        if tool_result.get("summary"):
            state["final_answer"] = f"{final.answer}\n\n执行摘要：{tool_result.get('summary')}"
        elif docs:
            state["final_answer"] = f"{final.answer}\n\n我已基于检索结果回答。"
        else:
            state["final_answer"] = final.answer

        state["citations"] = [
            {
                "doc_id": d.get("doc_id", ""),
                "source": d.get("source", ""),
                "title": d.get("title", ""),
                "chunk_id": d.get("chunk_id", ""),
                "score": float(d.get("score", 0.0)),
            }
            for d in docs[:4]
        ]
        return state

    def persist_state(self, state: AgentState) -> AgentState:
        self.session_repo.save_state(state["session_id"], dict(state))
        self.session_repo.append_message(
            session_id=state["session_id"],
            role="assistant",
            content=state.get("final_answer", ""),
            trace_id=state.get("trace_id"),
            step_summary=state.get("tool_result", {}).get("summary"),
        )
        return state
