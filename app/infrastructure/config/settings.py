from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Centralized runtime configuration.

    Design note:
    - We keep explicit defaults for local demo readiness.
    - In production, values are expected to come from environment variables.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["local", "dev", "test", "prod"] = "local"
    app_port: int = 8000
    log_level: str = "INFO"

    database_url: str = "sqlite:///./agent_app.db"
    redis_url: str = "redis://localhost:6379/0"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    langsmith_tracing: bool = False
    langsmith_api_key: str | None = None
    langsmith_project: str = "enterprise-agent-app"

    default_top_k: int = 4
    chunk_size: int = 500
    chunk_overlap: int = 100
    embedding_dimension: int = 128

    enable_mock_llm_when_no_api_key: bool = True
    mock_webhook_enabled: bool = True

    request_timeout_seconds: int = 30
    sql_query_row_limit: int = 200

    approval_timeout_minutes: int = 1440

    @property
    def is_mock_llm(self) -> bool:
        return not self.openai_api_key and self.enable_mock_llm_when_no_api_key

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql")


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    return AppSettings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
