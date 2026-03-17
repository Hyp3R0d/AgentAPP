from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.infrastructure.config.settings import get_settings
from app.infrastructure.llm.client import get_llm_client
from app.infrastructure.llm.prompts import SAFE_SQL_PROMPT
from app.infrastructure.llm.structured_output import SafeSQLResult, parse_json_to_model
from app.infrastructure.tools.base import ToolContext, ToolResult


class SQLQueryTool:
    name = "sql_query"
    high_risk = False

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.llm = get_llm_client()

    @staticmethod
    def _basic_sql_guard(sql: str) -> tuple[bool, str]:
        lowered = sql.strip().lower()
        if not lowered.startswith("select"):
            return False, "Only SELECT statements are allowed"
        blocked = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "replace", "merge"]
        if any(token in lowered for token in blocked):
            return False, "Dangerous SQL keyword detected"
        return True, "ok"

    def _is_sql_safe(self, sql: str) -> SafeSQLResult:
        ok, reason = self._basic_sql_guard(sql)
        if not ok:
            return SafeSQLResult(safe=False, reason=reason, normalized_sql=sql)

        llm_resp = self.llm.invoke(SAFE_SQL_PROMPT, sql)
        parsed = parse_json_to_model(
            llm_resp.text,
            SafeSQLResult,
            fallback=SafeSQLResult(safe=ok, reason=reason, normalized_sql=sql),
        )
        return parsed

    def invoke(self, ctx: ToolContext, tool_input: dict) -> ToolResult:
        sql = str(tool_input.get("sql", "")).strip()
        if not sql:
            return ToolResult(tool_name=self.name, success=False, error="sql is required", summary="SQL 为空")

        safe_check = self._is_sql_safe(sql)
        if not safe_check.safe:
            return ToolResult(
                tool_name=self.name,
                success=False,
                error=f"Unsafe SQL blocked: {safe_check.reason}",
                summary="SQL 安全检查未通过，仅允许只读 SELECT",
            )

        normalized = safe_check.normalized_sql.rstrip(";")
        lowered = normalized.lower()
        final_sql = normalized if " limit " in lowered else f"{normalized} LIMIT {self.settings.sql_query_row_limit}"

        try:
            result = self.db.execute(text(final_sql))
            columns = list(result.keys())
            rows = [dict(zip(columns, row)) for row in result.fetchall()]
            return ToolResult(
                tool_name=self.name,
                success=True,
                output={"rows": rows, "row_count": len(rows), "columns": columns},
                summary=f"SQL 执行成功，返回 {len(rows)} 行",
            )
        except Exception as exc:
            return ToolResult(
                tool_name=self.name,
                success=False,
                error=f"SQL execution failed: {exc}",
                summary="SQL 执行失败",
            )
