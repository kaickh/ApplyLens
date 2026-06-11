"""Repository protocol for workflow run persistence."""

from typing import Protocol

from app.core.tracing import TraceContext
from app.models.schemas import CandidateReport


class RunRepository(Protocol):
    """Persistence interface for analysis runs."""

    async def save(self, report: CandidateReport, trace: TraceContext) -> None:
        """Persist a completed analysis run."""

    async def get(self, trace_id: str) -> tuple[CandidateReport, TraceContext] | None:
        """Retrieve a run by trace identifier."""

    async def list_recent(self, limit: int = 20) -> list[CandidateReport]:
        """List recent analysis reports."""
