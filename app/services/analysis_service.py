"""Orchestrates screening analysis requests."""

from app.core.tracing import TraceContext
from app.guardrails.input_guardrails import check_inputs
from app.models.schemas import CandidateReport
from app.persistence.repository import RunRepository
from app.workflow.graph import run_workflow
from app.workflow.state import WorkflowDeps


class AnalysisService:
    """High-level service for running screening analyses."""

    def __init__(self, deps: WorkflowDeps, repository: RunRepository) -> None:
        self._deps = deps
        self._repository = repository
        self._traces: dict[str, TraceContext] = {}

    async def analyze(self, job_description: str, resume: str) -> CandidateReport:
        """Run input guardrails, execute workflow, persist, and return report."""
        guardrail = check_inputs(job_description, resume)
        if not guardrail.passed:
            details = "; ".join(v.detail for v in guardrail.violations)
            raise ValueError(f"Input guardrail failed: {details}")

        report, trace = await run_workflow(job_description, resume, self._deps)
        self._traces[report.trace_id] = trace
        await self._repository.save(report, trace)
        return report

    async def get_trace(self, trace_id: str) -> TraceContext | None:
        """Return trace context for a completed run."""
        if trace_id in self._traces:
            return self._traces[trace_id]
        stored = await self._repository.get(trace_id)
        if stored is None:
            return None
        _, trace = stored
        self._traces[trace_id] = trace
        return trace
