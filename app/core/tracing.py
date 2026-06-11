"""Workflow tracing, spans, and privacy-safe logging utilities."""

from __future__ import annotations

import hashlib
import logging
import time
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field

from app.core.config import get_settings

SpanKind = Literal["node", "agent", "tool"]


class Span(BaseModel):
    """A single traced operation within a workflow execution."""

    name: str
    kind: SpanKind
    start_ms: float
    end_ms: float | None = None
    duration_ms: float | None = None
    model: str | None = None
    usage: dict[str, int] = Field(default_factory=dict)
    cost_usd: float = 0.0
    metadata: dict[str, str] = Field(default_factory=dict)


class TraceContext(BaseModel):
    """Aggregated trace metadata for a workflow run."""

    trace_id: str = Field(default_factory=lambda: uuid4().hex)
    spans: list[Span] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    def start_span(self, name: str, kind: SpanKind, model: str | None = None) -> Span:
        """Begin a new span and append it to the trace."""
        span = Span(name=name, kind=kind, start_ms=time.perf_counter() * 1000, model=model)
        self.spans.append(span)
        return span

    def end_span(
        self,
        span: Span,
        usage: dict[str, int] | None = None,
        cost_usd: float = 0.0,
    ) -> None:
        """Finalize a span with timing and optional usage metadata."""
        end_ms = time.perf_counter() * 1000
        span.end_ms = end_ms
        span.duration_ms = end_ms - span.start_ms
        if usage is not None:
            span.usage = usage
        span.cost_usd = cost_usd

    @contextmanager
    def span(
        self, name: str, kind: SpanKind, model: str | None = None
    ) -> Generator[Span, None, None]:
        """Context manager that starts and ends a span automatically."""
        started = self.start_span(name, kind, model=model)
        try:
            yield started
        finally:
            self.end_span(started)

    def total_duration_ms(self) -> float:
        """Sum completed span durations."""
        return sum(s.duration_ms or 0.0 for s in self.spans)

    def total_cost_usd(self) -> float:
        """Sum span cost placeholders."""
        return sum(s.cost_usd for s in self.spans)


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger using application log level."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(get_settings().log_level)
    return logger


def redact(text: str) -> str:
    """Return a privacy-safe representation of sensitive text."""
    digest = hashlib.sha256(text.encode()).hexdigest()[:8]
    return f"<redacted len={len(text)} sha8={digest}>"
