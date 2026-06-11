"""Workflow state and dependency container."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypedDict

from app.agents.evidence_mapper import EvidenceMapperAgent
from app.agents.fit_assessor import FitAssessorAgent
from app.agents.gap_analyzer import GapAnalyzerAgent
from app.agents.job_description_parser import JobDescriptionParserAgent
from app.agents.report_writer import ReportWriterAgent
from app.agents.resume_coach import ResumeCoachAgent
from app.agents.resume_parser import ResumeParserAgent
from app.agents.rubric_generator import RubricGeneratorAgent
from app.agents.verifier import VerifierAgent
from app.ai.factory import build_provider
from app.ai.model_router import ModelRouter
from app.ai.provider import LLMProvider
from app.core.config import Settings, get_settings
from app.core.tracing import TraceContext
from app.guardrails.policy import GuardrailReport
from app.models.schemas import (
    CandidateReport,
    EvidenceMap,
    FitAssessment,
    FitScore,
    GapAnalysis,
    ParsedJobDescription,
    ParsedResume,
    ResumeImprovementSuggestions,
    ScreeningRubric,
    VerificationResult,
)


class WorkflowState(TypedDict, total=False):
    """Typed state carried through the LangGraph workflow."""

    job_description: str
    resume: str
    trace: TraceContext
    input_guardrail: GuardrailReport
    parsed_jd: ParsedJobDescription
    rubric: ScreeningRubric
    parsed_resume: ParsedResume
    evidence: EvidenceMap
    assessments: FitAssessment
    fit_score: FitScore
    gaps: GapAnalysis
    suggestions: ResumeImprovementSuggestions
    verification: VerificationResult
    output_guardrail: GuardrailReport
    report: CandidateReport
    error: str


@dataclass
class WorkflowDeps:
    """Instantiated agents and shared services for workflow nodes."""

    provider: LLMProvider
    router: ModelRouter
    jd_parser: JobDescriptionParserAgent
    rubric_generator: RubricGeneratorAgent
    resume_parser: ResumeParserAgent
    evidence_mapper: EvidenceMapperAgent
    fit_assessor: FitAssessorAgent
    gap_analyzer: GapAnalyzerAgent
    resume_coach: ResumeCoachAgent
    verifier: VerifierAgent
    report_writer: ReportWriterAgent


def build_deps(settings: Settings | None = None) -> WorkflowDeps:
    """Construct workflow dependencies from application settings."""
    settings = settings or get_settings()
    provider = build_provider(settings)
    router = ModelRouter()
    return WorkflowDeps(
        provider=provider,
        router=router,
        jd_parser=JobDescriptionParserAgent(provider, router),
        rubric_generator=RubricGeneratorAgent(provider, router),
        resume_parser=ResumeParserAgent(provider, router),
        evidence_mapper=EvidenceMapperAgent(provider, router),
        fit_assessor=FitAssessorAgent(provider, router),
        gap_analyzer=GapAnalyzerAgent(provider, router),
        resume_coach=ResumeCoachAgent(provider, router),
        verifier=VerifierAgent(provider, router),
        report_writer=ReportWriterAgent(provider, router),
    )
