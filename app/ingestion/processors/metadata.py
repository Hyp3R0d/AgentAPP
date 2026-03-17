from __future__ import annotations

from datetime import datetime, timezone


def build_chunk_metadata(
    *,
    doc_id: str,
    source: str,
    title: str,
    chunk_id: str,
    permission_tag: str,
) -> dict:
    return {
        "doc_id": doc_id,
        "source": source,
        "title": title,
        "chunk_id": chunk_id,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "permission_tag": permission_tag,
    }
