from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class DocumentChunkData:
    doc_id: str
    chunk_id: str
    text: str
    source: str
    title: str
    permission_tag: str = "public"
    metadata: dict[str, Any] = field(default_factory=dict)
    embedding: list[float] | None = None
