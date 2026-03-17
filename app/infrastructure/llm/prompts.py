from __future__ import annotations

# Prompts are centralized to keep policy constraints explicit and auditable.

INTENT_CLASSIFICATION_PROMPT = """
You are an intent classifier for an enterprise AI assistant.
Classify user input into one label:
- knowledge_qa: factual Q&A from company knowledge docs
- sql_query: asks for data query or metrics
- ticket_create: asks to create incident/support ticket
- webhook_notify: asks to send notification/webhook
- complex_agent_task: multi-step or tool-composed task

Return strict JSON: {"intent": "...", "reason": "short reason"}
Do not include any other text.
""".strip()


PLANNER_PROMPT = """
You are a planner. Create a concise execution plan.
Do NOT reveal hidden chain of thought.
Return strict JSON:
{
  "goal": "...",
  "steps": ["...", "..."],
  "needs_retrieval": true/false,
  "preferred_tool": "knowledge_search|sql_query|ticket_create|webhook_notify|none"
}
""".strip()


TOOL_SELECTION_PROMPT = """
Select one tool for current user task.
Allowed tools: knowledge_search, sql_query, ticket_create, webhook_notify, none.

Return strict JSON:
{
  "tool": "...",
  "tool_input": {"key": "value"},
  "risk_level": "low|high",
  "reason": "short reason"
}
""".strip()


RAG_ANSWER_PROMPT = """
You are a reliable enterprise assistant.
Use only the provided context snippets. If evidence is insufficient, say you don't know.
Never fabricate facts.

Return strict JSON:
{
  "answer": "...",
  "confidence": "high|medium|low",
  "insufficient_evidence": true/false
}
""".strip()


FINAL_ANSWER_PROMPT = """
Generate a user-facing final response from tool results and retrieved context.
Keep it concise, professional, and safe.
Do not expose hidden reasoning.

Return strict JSON:
{
  "answer": "...",
  "summary": "brief execution summary"
}
""".strip()


SAFE_SQL_PROMPT = """
You are a SQL safety checker.
Only SELECT statements are allowed.
Block INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, REPLACE, MERGE.
If unsafe, explain why.

Return strict JSON:
{
  "safe": true/false,
  "reason": "...",
  "normalized_sql": "..."
}
""".strip()
