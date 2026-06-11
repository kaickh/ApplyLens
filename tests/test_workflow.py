"""Tests for LangGraph workflow execution."""

import pytest

from app.core.constants import DISCLAIMER
from app.workflow.graph import run_workflow
from app.workflow.state import WorkflowDeps
from evals.fixtures.sample_inputs import SAMPLE_JD, SAMPLE_RESUME


@pytest.mark.asyncio
async def test_run_workflow_end_to_end(deps: WorkflowDeps) -> None:
    """Workflow should produce a complete candidate report."""
    report, trace = await run_workflow(SAMPLE_JD, SAMPLE_RESUME, deps)
    assert report.disclaimer
    assert DISCLAIMER in report.disclaimer
    assert report.trace_id
    assert 0 <= report.fit_score.overall <= 100
    assert report.verification.flags
    assert report.narrative
    assert len(trace.spans) > 0
