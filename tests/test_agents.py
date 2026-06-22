"""Tests for specialized agents."""

from typing import TypeVar

import pytest
from pydantic import BaseModel

from app.agents.evidence_mapper import EvidenceMapperAgent
from app.agents.fit_assessor import FitAssessorAgent
from app.agents.gap_analyzer import GapAnalyzerAgent
from app.agents.job_description_parser import JobDescriptionParserAgent
from app.agents.report_writer import ReportWriterAgent
from app.agents.resume_coach import ResumeCoachAgent
from app.agents.resume_parser import ResumeParserAgent
from app.agents.rubric_generator import RubricGeneratorAgent
from app.agents.verifier import VerifierAgent
from app.ai.manager import LLMManager
from app.ai.mock_provider import MockProvider
from app.ai.policy import TaskTierPolicy
from app.ai.provider import ProviderParseError
from app.ai.schemas import ModelParams, PromptSpec
from app.ai.tiers import mock_tier_config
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

T = TypeVar("T", bound=BaseModel)


@pytest.fixture
def trace() -> TraceContext:
    """Return a fresh trace context."""
    return TraceContext()


@pytest.fixture
def manager() -> LLMManager:
    """Return a mock-configured LLM manager."""
    return LLMManager(providers={"mock": MockProvider()}, tier_config=mock_tier_config())


@pytest.fixture
def policy() -> TaskTierPolicy:
    """Return the default task tier policy."""
    return TaskTierPolicy()


@pytest.mark.asyncio
async def test_job_description_parser_agent(
    manager: LLMManager, policy: TaskTierPolicy, trace: TraceContext
) -> None:
    """JobDescriptionParserAgent should return ParsedJobDescription."""
    agent = JobDescriptionParserAgent(manager, policy)
    result = await agent.run(SAMPLE_JD, trace)
    assert result.title
    assert result.seniority


@pytest.mark.asyncio
async def test_rubric_generator_agent(
    manager: LLMManager, policy: TaskTierPolicy, trace: TraceContext
) -> None:
    """RubricGeneratorAgent should return ScreeningRubric with normalized weights."""
    jd_agent = JobDescriptionParserAgent(manager, policy)
    parsed = await jd_agent.run(SAMPLE_JD, trace)
    agent = RubricGeneratorAgent(manager, policy)
    rubric = await agent.run(parsed, trace)
    total = sum(c.weight for c in rubric.criteria)
    assert abs(total - 1.0) < 0.01


@pytest.mark.asyncio
async def test_resume_parser_agent(
    manager: LLMManager, policy: TaskTierPolicy, trace: TraceContext
) -> None:
    """ResumeParserAgent should return ParsedResume."""
    agent = ResumeParserAgent(manager, policy)
    result = await agent.run(SAMPLE_RESUME, trace)
    assert result.experience


@pytest.mark.asyncio
async def test_evidence_mapper_invariant(
    manager: LLMManager, policy: TaskTierPolicy, trace: TraceContext
) -> None:
    """Evidence criterion_ids should be subset of rubric criterion_ids."""
    jd = await JobDescriptionParserAgent(manager, policy).run(SAMPLE_JD, trace)
    rubric = await RubricGeneratorAgent(manager, policy).run(jd, trace)
    resume = await ResumeParserAgent(manager, policy).run(SAMPLE_RESUME, trace)
    evidence = await EvidenceMapperAgent(manager, policy).run(
        EvidenceMapperInput(rubric=rubric, resume=resume),
        trace,
    )
    rubric_ids = {c.criterion_id for c in rubric.criteria}
    for item in evidence.mapped:
        assert item.criterion_id in rubric_ids


@pytest.mark.asyncio
async def test_full_agent_chain(
    manager: LLMManager, policy: TaskTierPolicy, trace: TraceContext
) -> None:
    """Run remaining agents in sequence and verify output types."""
    jd = await JobDescriptionParserAgent(manager, policy).run(SAMPLE_JD, trace)
    rubric = await RubricGeneratorAgent(manager, policy).run(jd, trace)
    resume = await ResumeParserAgent(manager, policy).run(SAMPLE_RESUME, trace)
    evidence = await EvidenceMapperAgent(manager, policy).run(
        EvidenceMapperInput(rubric=rubric, resume=resume),
        trace,
    )
    assessments = await FitAssessorAgent(manager, policy).run(
        FitAssessorInput(rubric=rubric, evidence=evidence),
        trace,
    )
    fit_score = FitScore(overall=50.0, band="moderate", per_criterion={})
    gaps = await GapAnalyzerAgent(manager, policy).run(
        GapAnalyzerInput(rubric=rubric, assessments=assessments, fit_score=fit_score),
        trace,
    )
    suggestions = await ResumeCoachAgent(manager, policy).run(
        ResumeCoachInput(gaps=gaps, resume=resume, evidence=evidence),
        trace,
    )
    verification = await VerifierAgent(manager, policy).run(
        VerifierInput(suggestions=suggestions, resume=resume),
        trace,
    )
    narrative = await ReportWriterAgent(manager, policy).run(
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


class FlakyProvider:
    """Provider that fails once with ProviderParseError then succeeds."""

    name = "flaky"
    _calls = 0

    async def complete_structured(
        self,
        *,
        prompt: PromptSpec,
        schema: type[T],
        model: str,
        params: ModelParams,
        trace: TraceContext,
    ) -> T:
        """Raise parse error once, then delegate to mock."""
        self._calls += 1
        if self._calls == 1:
            raise ProviderParseError("Invalid JSON from provider")
        return await MockProvider().complete_structured(
            prompt=prompt,
            schema=schema,
            model=model,
            params=params,
            trace=trace,
        )


@pytest.mark.asyncio
async def test_agent_retries_on_parse_error(policy: TaskTierPolicy, trace: TraceContext) -> None:
    """BaseAgent should retry once on ProviderParseError and succeed."""
    flaky = FlakyProvider()
    manager = LLMManager(providers={"mock": flaky}, tier_config=mock_tier_config())
    agent = JobDescriptionParserAgent(manager, policy)
    result = await agent.run(SAMPLE_JD, trace)
    assert result.title
    assert flaky._calls == 2
