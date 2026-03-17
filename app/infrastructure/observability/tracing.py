from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from time import perf_counter
from uuid import uuid4


_trace_id_var: ContextVar[str | None] = ContextVar("trace_id", default=None)


def new_trace_id() -> str:
    trace_id = str(uuid4())
    _trace_id_var.set(trace_id)
    return trace_id


def get_trace_id() -> str | None:
    return _trace_id_var.get()


def set_trace_id(trace_id: str) -> None:
    _trace_id_var.set(trace_id)


@dataclass(slots=True)
class SpanResult:
    name: str
    duration_ms: float


class TraceSpan:
    def __init__(self, name: str):
        self.name = name
        self._start = 0.0
        self.result: SpanResult | None = None

    def __enter__(self) -> "TraceSpan":
        self._start = perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        duration = (perf_counter() - self._start) * 1000
        self.result = SpanResult(name=self.name, duration_ms=duration)


def start_span(name: str) -> TraceSpan:
    return TraceSpan(name)
