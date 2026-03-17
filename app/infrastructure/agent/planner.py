from __future__ import annotations

from app.infrastructure.llm.client import BaseLLMClient
from app.infrastructure.llm.prompts import (
    INTENT_CLASSIFICATION_PROMPT,
    PLANNER_PROMPT,
    TOOL_SELECTION_PROMPT,
)
from app.infrastructure.llm.structured_output import (
    IntentResult,
    PlanResult,
    ToolSelectionResult,
    parse_json_to_model,
)


class AgentPlanner:
    def __init__(self, llm: BaseLLMClient):
        self.llm = llm

    def classify_intent(self, user_message: str) -> IntentResult:
        resp = self.llm.invoke(INTENT_CLASSIFICATION_PROMPT, user_message)
        return parse_json_to_model(
            resp.text,
            IntentResult,
            fallback=IntentResult(intent="knowledge_qa", reason="fallback"),
        )

    def plan_task(self, user_message: str) -> PlanResult:
        resp = self.llm.invoke(PLANNER_PROMPT, user_message)
        return parse_json_to_model(
            resp.text,
            PlanResult,
            fallback=PlanResult(
                goal="Handle user request",
                steps=["Understand", "Execute", "Respond"],
                needs_retrieval=True,
                preferred_tool="knowledge_search",
            ),
        )

    def select_tool(self, user_message: str) -> ToolSelectionResult:
        resp = self.llm.invoke(TOOL_SELECTION_PROMPT, user_message)
        return parse_json_to_model(
            resp.text,
            ToolSelectionResult,
            fallback=ToolSelectionResult(tool="knowledge_search", tool_input={"query": user_message}),
        )
