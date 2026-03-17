from __future__ import annotations

from app.infrastructure.config.settings import get_settings
from app.infrastructure.tools.base import ToolContext, ToolResult


class WebhookNotifyTool:
    name = "webhook_notify"
    high_risk = True

    def __init__(self):
        self.settings = get_settings()

    def invoke(self, ctx: ToolContext, tool_input: dict) -> ToolResult:
        message = str(tool_input.get("message", "")).strip()
        channel = str(tool_input.get("channel", "general")).strip() or "general"
        if not message:
            return ToolResult(tool_name=self.name, success=False, error="message is required", summary="通知内容为空")

        # Default behavior is mock-only to keep local demo safe.
        payload = {
            "delivered": False,
            "mode": "mock" if self.settings.mock_webhook_enabled else "disabled",
            "channel": channel,
            "message": message,
        }
        if self.settings.mock_webhook_enabled:
            payload["delivered"] = True

        return ToolResult(
            tool_name=self.name,
            success=True,
            output=payload,
            summary=f"通知已模拟发送到 {channel}",
        )
