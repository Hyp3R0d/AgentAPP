from __future__ import annotations

import json
from typing import Any

from app.infrastructure.config.settings import get_settings

try:
    import redis
except Exception:  # pragma: no cover
    redis = None


class RedisStateStore:
    """Redis wrapper with in-memory fallback for local reliability."""

    def __init__(self):
        self.settings = get_settings()
        self._memory: dict[str, str] = {}
        self._client = None

        if redis is not None:
            try:
                client = redis.Redis.from_url(self.settings.redis_url, decode_responses=True)
                client.ping()
                self._client = client
            except Exception:
                self._client = None

    def set_json(self, key: str, payload: dict[str, Any], ttl_seconds: int | None = None) -> None:
        data = json.dumps(payload, ensure_ascii=False)
        if self._client:
            self._client.set(name=key, value=data, ex=ttl_seconds)
        else:
            self._memory[key] = data

    def get_json(self, key: str) -> dict[str, Any] | None:
        raw = self._client.get(key) if self._client else self._memory.get(key)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except Exception:
            return None

    def push_queue(self, queue_name: str, payload: dict[str, Any]) -> None:
        data = json.dumps(payload, ensure_ascii=False)
        if self._client:
            self._client.rpush(queue_name, data)
        else:
            key = f"queue:{queue_name}"
            existing = self._memory.get(key, "[]")
            arr = json.loads(existing)
            arr.append(data)
            self._memory[key] = json.dumps(arr)
