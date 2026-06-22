"""Tests for the mock LLM provider."""

import pytest

from app.ai.mock_provider import MockProvider
from app.ai.schemas import ModelParams, PromptSpec
from app.core.tracing import TraceContext
from app.models.schemas import (
    EvidenceMap,
    FitAssessment,
    GapAnalysis,
    ParsedJobDescription,
    ParsedResume,
    ReportNarrative,
    ResumeImprovementSuggestions,
    ScreeningRubric,
    VerificationResult,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "schema",
    [
        ParsedJobDescription,
        ScreeningRubric,
        ParsedResume,
        EvidenceMap,
        FitAssessment,
        GapAnalysis,
        ResumeImprovementSuggestions,
        VerificationResult,
        ReportNarrative,
    ],
)
async def test_mock_provider_returns_valid_schema(schema: type) -> None:
    """MockProvider should return valid instances for all registered schemas."""
    provider = MockProvider()
    trace = TraceContext()
    prompt = PromptSpec(system="s", user="test input " * 50)
    result = await provider.complete_structured(
        prompt=prompt,
        schema=schema,
        model="mock",
        params=ModelParams(),
        trace=trace,
    )
    assert isinstance(result, schema)
    assert len(trace.spans) == 1
    assert trace.spans[0].usage.get("total_tokens", 0) > 0
    assert trace.total_cost_usd() > 0
