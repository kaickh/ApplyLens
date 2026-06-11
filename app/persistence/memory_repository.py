"""In-memory run repository for Milestone 1."""

from app.core.tracing import TraceContext
from app.models.schemas import CandidateReport


class MemoryRunRepository:
    """Simple in-memory storage for workflow runs."""

    def __init__(self) -> None:
        self._runs: dict[str, tuple[CandidateReport, TraceContext]] = {}

    async def save(self, report: CandidateReport, trace: TraceContext) -> None:
        """Store a report and its trace context."""
        self._runs[report.trace_id] = (report, trace)

    async def get(self, trace_id: str) -> tuple[CandidateReport, TraceContext] | None:
        """Retrieve a stored run by trace id."""
        return self._runs.get(trace_id)

    async def list_recent(self, limit: int = 20) -> list[CandidateReport]:
        """Return the most recently saved reports."""
        reports = [pair[0] for pair in self._runs.values()]
        return reports[-limit:]
