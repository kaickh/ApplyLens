"""Tests for specialized agents."""

import pytest

from app.agents.evidence_mapper import EvidenceMapperAgent
from app.agents.fit_assessor import FitAssessorAgent
from app.agents.gap_analyzer import GapAnalyzerAgent
from app.agents.job_description_parser import JobDescriptionParserAgent
from app.agents.report_writer import ReportWriterAgent
from app.agents.resume_coach import ResumeCoachAgent
from app.agents.resume_parser import ResumeParserAgent
from app.agents.rubric_generator import RubricGeneratorAgent
from app.agents.verifier import VerifierAgent
from app.ai.mock_provider import MockProvider
from app.ai.model_router import ModelRouter
from app.core.tracing import TraceContext
from app.models.schemas import (
    EvidenceMapperInput,
    FitAssessorInput,
    FitScore,
    GapAnalyzerInput,
    ReportWriterInput,
    ResumeCoachInput,
    VerifierInput,
)
from evals.fixtures.sample_inputs import SAMPLE_JD, SAMPLE_RESUME


@pytest.fixture
def trace() -> TraceContext:
    """Return a fresh trace context."""
    return TraceContext()


@pytest.fixture
def provider() -> MockProvider:
    """Return a mock provider."""
    return MockProvider()


@pytest.fixture
def router() -> ModelRouter:
    """Return a model router."""
    return ModelRouter()


@pytest.mark.asyncio
async def test_job_description_parser_agent(
    provider: MockProvider, router: ModelRouter, trace: TraceContext
) -> None:
    """JobDescriptionParserAgent should return ParsedJobDescription."""
    agent = JobDescriptionParserAgent(provider, router)
    result = await agent.run(SAMPLE_JD, trace)
    assert result.title
    assert result.seniority


@pytest.mark.asyncio
async def test_rubric_generator_agent(
    provider: MockProvider, router: ModelRouter, trace: TraceContext
) -> None:
    """RubricGeneratorAgent should return ScreeningRubric with normalized weights."""
    jd_agent = JobDescriptionParserAgent(provider, router)
    parsed = await jd_agent.run(SAMPLE_JD, trace)
    agent = RubricGeneratorAgent(provider, router)
    rubric = await agent.run(parsed, trace)
    total = sum(c.weight for c in rubric.criteria)
    assert abs(total - 1.0) < 0.01


@pytest.mark.asyncio
async def test_resume_parser_agent(
    provider: MockProvider, router: ModelRouter, trace: TraceContext
) -> None:
    """ResumeParserAgent should return ParsedResume."""
    agent = ResumeParserAgent(provider, router)
    result = await agent.run(SAMPLE_RESUME, trace)
    assert result.experience


@pytest.mark.asyncio
async def test_evidence_mapper_invariant(
    provider: MockProvider, router: ModelRouter, trace: TraceContext
) -> None:
    """Evidence criterion_ids should be subset of rubric criterion_ids."""
    jd = await JobDescriptionParserAgent(provider, router).run(SAMPLE_JD, trace)
    rubric = await RubricGeneratorAgent(provider, router).run(jd, trace)
    resume = await ResumeParserAgent(provider, router).run(SAMPLE_RESUME, trace)
    evidence = await EvidenceMapperAgent(provider, router).run(
        EvidenceMapperInput(rubric=rubric, resume=resume),
        trace,
    )
    rubric_ids = {c.criterion_id for c in rubric.criteria}
    for item in evidence.mapped:
        assert item.criterion_id in rubric_ids


@pytest.mark.asyncio
async def test_full_agent_chain(
    provider: MockProvider, router: ModelRouter, trace: TraceContext
) -> None:
    """Run remaining agents in sequence and verify output types."""
    jd = await JobDescriptionParserAgent(provider, router).run(SAMPLE_JD, trace)
    rubric = await RubricGeneratorAgent(provider, router).run(jd, trace)
    resume = await ResumeParserAgent(provider, router).run(SAMPLE_RESUME, trace)
    evidence = await EvidenceMapperAgent(provider, router).run(
        EvidenceMapperInput(rubric=rubric, resume=resume),
        trace,
    )
    assessments = await FitAssessorAgent(provider, router).run(
        FitAssessorInput(rubric=rubric, evidence=evidence),
        trace,
    )
    fit_score = FitScore(overall=50.0, band="moderate", per_criterion={})
    gaps = await GapAnalyzerAgent(provider, router).run(
        GapAnalyzerInput(rubric=rubric, assessments=assessments, fit_score=fit_score),
        trace,
    )
    suggestions = await ResumeCoachAgent(provider, router).run(
        ResumeCoachInput(gaps=gaps, resume=resume, evidence=evidence),
        trace,
    )
    verification = await VerifierAgent(provider, router).run(
        VerifierInput(suggestions=suggestions, resume=resume),
        trace,
    )
    narrative = await ReportWriterAgent(provider, router).run(
        ReportWriterInput(
            title=jd.title,
            fit_score=fit_score,
            rubric=rubric,
            evidence=evidence,
            assessments=assessments,
            gaps=gaps,
            suggestions=suggestions,
            verification=verification,
        ),
        trace,
    )
    assert narrative.narrative
    assert verification.flags
