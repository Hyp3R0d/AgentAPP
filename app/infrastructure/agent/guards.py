from __future__ import annotations


HIGH_RISK_TOOLS = {"ticket_create", "webhook_notify"}


def is_high_risk_tool(tool_name: str) -> bool:
    return tool_name in HIGH_RISK_TOOLS
