from __future__ import annotations

from sqlalchemy.orm import Session

from app.infrastructure.agent.nodes import AgentNodeFactory
from app.infrastructure.agent.state import AgentState
from app.infrastructure.llm.client import get_llm_client

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover
    END = "__end__"
    START = "__start__"
    StateGraph = None


class AgentGraphRuntime:
    """LangGraph runtime with safe fallback sequential execution."""

    def __init__(self, db: Session):
        self.db = db
        self.llm = get_llm_client()
        self.nodes = AgentNodeFactory(db, self.llm)
        self._compiled = self._build_graph()

    def _build_graph(self):
        if StateGraph is None:
            return None

        graph = StateGraph(AgentState)
        graph.add_node("classify_intent", self.nodes.classify_intent)
        graph.add_node("plan_task", self.nodes.plan_task)
        graph.add_node("retrieve_context", self.nodes.retrieve_context)
        graph.add_node("decide_tool", self.nodes.decide_tool)
        graph.add_node("check_risk", self.nodes.check_risk)
        graph.add_node("wait_for_approval", self.nodes.wait_for_approval)
        graph.add_node("execute_tool", self.nodes.execute_tool)
        graph.add_node("synthesize_answer", self.nodes.synthesize_answer)
        graph.add_node("persist_state", self.nodes.persist_state)

        graph.add_edge(START, "classify_intent")
        graph.add_edge("classify_intent", "plan_task")
        graph.add_edge("plan_task", "retrieve_context")
        graph.add_edge("retrieve_context", "decide_tool")
        graph.add_edge("decide_tool", "check_risk")
        graph.add_edge("check_risk", "wait_for_approval")

        def approval_route(state: AgentState) -> str:
            if state.get("approval_required") and state.get("approval_status") == "pending":
                return "synthesize_answer"
            return "execute_tool"

        graph.add_conditional_edges("wait_for_approval", approval_route, {"synthesize_answer": "synthesize_answer", "execute_tool": "execute_tool"})
        graph.add_edge("execute_tool", "synthesize_answer")
        graph.add_edge("synthesize_answer", "persist_state")
        graph.add_edge("persist_state", END)
        return graph.compile()

    def invoke(self, state: AgentState) -> AgentState:
        if self._compiled is not None:
            return self._compiled.invoke(state)
        return self._invoke_fallback(state)

    def _invoke_fallback(self, state: AgentState) -> AgentState:
        state = self.nodes.classify_intent(state)
        state = self.nodes.plan_task(state)
        state = self.nodes.retrieve_context(state)
        state = self.nodes.decide_tool(state)
        state = self.nodes.check_risk(state)
        state = self.nodes.wait_for_approval(state)
        if state.get("approval_required") and state.get("approval_status") == "pending":
            state = self.nodes.synthesize_answer(state)
            state = self.nodes.persist_state(state)
            return state
        state = self.nodes.execute_tool(state)
        state = self.nodes.synthesize_answer(state)
        state = self.nodes.persist_state(state)
        return state
