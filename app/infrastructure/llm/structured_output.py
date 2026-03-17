from __future__ import annotations

import json
from typing import TypeVar

from pydantic import BaseModel


class IntentResult(BaseModel):
    intent: str
    reason: str = ""


class PlanResult(BaseModel):
    goal: str
    steps: list[str]
    needs_retrieval: bool = True
    preferred_tool: str = "none"


class ToolSelectionResult(BaseModel):
    tool: str
    tool_input: dict
    risk_level: str = "low"
    reason: str = ""


class RagAnswerResult(BaseModel):
    answer: str
    confidence: str = "low"
    insufficient_evidence: bool = False


class FinalAnswerResult(BaseModel):
    answer: str
    summary: str = ""


class SafeSQLResult(BaseModel):
    safe: bool
    reason: str
    normalized_sql: str = ""


T = TypeVar("T", bound=BaseModel)


def _extract_json_payload(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("```"):
        # remove fenced blocks when model outputs markdown
        lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
        text = "\n".join(lines)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start : end + 1])
        raise


def parse_json_to_model(raw_text: str, model_cls: type[T], fallback: T) -> T:
    try:
        payload = _extract_json_payload(raw_text)
        return model_cls.model_validate(payload)
    except Exception:
        return fallback
