"""Deterministic mock LLM provider for Milestone 1."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import TypeVar

from pydantic import BaseModel

from app.ai.schemas import ModelParams, PromptSpec, Usage
from app.core.tracing import TraceContext
from app.models.enums import FitLevel, Seniority, VerificationStatus
from app.models.schemas import (
    CriterionAssessment,
    EvidenceItem,
    EvidenceMap,
    FitAssessment,
    Gap,
    GapAnalysis,
    ImprovementSuggestion,
    ParsedJobDescription,
    ParsedResume,
    ReportNarrative,
    ResumeExperience,
    ResumeImprovementSuggestions,
    RubricCriterion,
    ScreeningRubric,
    VerificationFlag,
    VerificationResult,
)

T = TypeVar("T", bound=BaseModel)

MOCK_USAGE = Usage(prompt_tokens=120, completion_tokens=80, total_tokens=200)
MOCK_COST_USD = 0.0002

CRITERION_IDS = [
    "python-proficiency",
    "system-design",
    "cloud-platforms",
    "communication",
]


def _input_scale(prompt: PromptSpec) -> int:
    """Derive a deterministic scale factor from prompt length."""
    return max(1, len(prompt.user) // 200)


def _build_parsed_jd(prompt: PromptSpec) -> ParsedJobDescription:
    """Build a deterministic parsed job description fixture."""
    scale = _input_scale(prompt)
    return ParsedJobDescription(
        title="Senior Software Engineer",
        requirements=[
            "5+ years Python experience",
            "Experience with distributed systems",
            f"Cloud platform experience (scale={scale})",
        ],
        responsibilities=[
            "Design and implement backend services",
            "Collaborate with cross-functional teams",
            "Mentor junior engineers",
        ],
        skills=["Python", "AWS", "PostgreSQL", "FastAPI"],
        seniority=Seniority.SENIOR,
        domain="Technology / SaaS",
        notes="Parsed via mock provider",
    )


def _build_rubric(prompt: PromptSpec) -> ScreeningRubric:
    """Build a deterministic screening rubric fixture."""
    criteria = [
        RubricCriterion(
            criterion_id=CRITERION_IDS[0],
            name="Python Proficiency",
            description="Depth of Python experience and best practices",
            weight=0.35,
            rationale="Core language for the role",
        ),
        RubricCriterion(
            criterion_id=CRITERION_IDS[1],
            name="System Design",
            description="Ability to design scalable distributed systems",
            weight=0.30,
            rationale="Senior role requires architecture skills",
        ),
        RubricCriterion(
            criterion_id=CRITERION_IDS[2],
            name="Cloud Platforms",
            description="Experience deploying to cloud infrastructure",
            weight=0.20,
            rationale="Production systems run on AWS",
        ),
        RubricCriterion(
            criterion_id=CRITERION_IDS[3],
            name="Communication",
            description="Clear technical communication and collaboration",
            weight=0.15,
            rationale="Cross-functional collaboration is essential",
        ),
    ]
    return ScreeningRubric(
        criteria=criteria,
        summary="Likely screening rubric based on the provided job description",
    )


def _build_parsed_resume(prompt: PromptSpec) -> ParsedResume:
    """Build a deterministic parsed resume fixture."""
    scale = _input_scale(prompt)
    return ParsedResume(
        name="Alex Candidate",
        summary="Backend engineer with Python and cloud experience",
        experience=[
            ResumeExperience(
                company="TechCorp",
                role="Software Engineer",
                start="2020",
                end="Present",
                bullets=[
                    "Built Python microservices handling 10k req/s",
                    "Deployed services on AWS using ECS and RDS",
                    f"Led design review for payment subsystem (scale={scale})",
                ],
            )
        ],
        skills=["Python", "AWS", "PostgreSQL", "Docker"],
        projects=["Open-source CLI tool for API testing"],
        education=["B.S. Computer Science, State University"],
    )


def _build_evidence_map(prompt: PromptSpec) -> EvidenceMap:
    """Build a deterministic evidence map fixture."""
    _ = _input_scale(prompt)
    return EvidenceMap(
        mapped=[
            EvidenceItem(
                criterion_id=CRITERION_IDS[0],
                quote="Built Python microservices handling 10k req/s",
                source="experience[0].bullets[0]",
                relevance=0.9,
            ),
            EvidenceItem(
                criterion_id=CRITERION_IDS[2],
                quote="Deployed services on AWS using ECS and RDS",
                source="experience[0].bullets[1]",
                relevance=0.85,
            ),
            EvidenceItem(
                criterion_id=CRITERION_IDS[3],
                quote="Led design review for payment subsystem",
                source="experience[0].bullets[2]",
                relevance=0.7,
            ),
        ],
        missing_criteria=[CRITERION_IDS[1]],
    )


def _build_fit_assessment(prompt: PromptSpec) -> FitAssessment:
    """Build a deterministic fit assessment fixture."""
    _ = _input_scale(prompt)
    return FitAssessment(
        assessments=[
            CriterionAssessment(
                criterion_id=CRITERION_IDS[0],
                fit=FitLevel.STRONG,
                confidence=0.9,
                reasoning="Your resume appears to demonstrate strong Python experience",
                evidence_refs=["experience[0].bullets[0]"],
            ),
            CriterionAssessment(
                criterion_id=CRITERION_IDS[1],
                fit=FitLevel.MISSING,
                confidence=0.8,
                reasoning=(
                    "This criterion may be weaker because no system design evidence was found"
                ),
                evidence_refs=[],
            ),
            CriterionAssessment(
                criterion_id=CRITERION_IDS[2],
                fit=FitLevel.MODERATE,
                confidence=0.75,
                reasoning=(
                    "Based on the provided job description, cloud experience is present but limited"
                ),
                evidence_refs=["experience[0].bullets[1]"],
            ),
            CriterionAssessment(
                criterion_id=CRITERION_IDS[3],
                fit=FitLevel.MODERATE,
                confidence=0.7,
                reasoning="Collaboration evidence is present but could be stronger",
                evidence_refs=["experience[0].bullets[2]"],
            ),
        ]
    )


def _build_gap_analysis(prompt: PromptSpec) -> GapAnalysis:
    """Build a deterministic gap analysis fixture."""
    _ = _input_scale(prompt)
    return GapAnalysis(
        gaps=[
            Gap(
                criterion_id=CRITERION_IDS[1],
                severity="high",
                description="No explicit system design evidence in resume",
                impact="May reduce perceived seniority fit",
            ),
            Gap(
                criterion_id=CRITERION_IDS[3],
                severity="low",
                description="Communication evidence could be more quantified",
                impact="Minor impact on overall screening impression",
            ),
        ],
        summary=(
            "Primary gap is missing system design evidence; "
            "cloud and Python strengths are present"
        ),
    )


def _build_suggestions(prompt: PromptSpec) -> ResumeImprovementSuggestions:
    """Build deterministic resume coaching suggestions."""
    _ = _input_scale(prompt)
    return ResumeImprovementSuggestions(
        suggestions=[
            ImprovementSuggestion(
                target="experience[0].bullets[2]",
                original="Led design review for payment subsystem",
                suggestion=(
                    "Led design review for payment subsystem, documenting architecture "
                    "decisions and trade-offs for a distributed payment service"
                ),
                grounded_in=["experience[0].bullets[2]"],
                introduces_new_claim=False,
            ),
            ImprovementSuggestion(
                target="experience[0]",
                original="",
                suggestion="Add a bullet describing a system you architected end-to-end",
                grounded_in=[],
                introduces_new_claim=True,
            ),
        ]
    )


def _build_verification(prompt: PromptSpec) -> VerificationResult:
    """Build deterministic verification results."""
    _ = _input_scale(prompt)
    return VerificationResult(
        flags=[
            VerificationFlag(
                suggestion_index=0,
                status=VerificationStatus.PASS,
                reason="Suggestion is grounded in existing resume evidence",
            ),
            VerificationFlag(
                suggestion_index=1,
                status=VerificationStatus.NEEDS_CONFIRMATION,
                reason="This recommendation requires confirmation; it introduces a new claim",
            ),
        ],
        overall=VerificationStatus.NEEDS_CONFIRMATION,
        requires_human_review=True,
    )


def _build_report_narrative(prompt: PromptSpec) -> ReportNarrative:
    """Build a deterministic report narrative."""
    scale = _input_scale(prompt)
    return ReportNarrative(
        narrative=(
            "This is a simulated analysis based on the provided job description. "
            "Your resume appears to demonstrate strong Python proficiency and moderate "
            f"cloud platform experience. The likely screening rubric highlights a gap "
            f"in system design evidence (detail_level={scale}). "
            "One coaching suggestion requires confirmation before use."
        )
    )


BUILDERS: dict[type[BaseModel], Callable[[PromptSpec], BaseModel]] = {
    ParsedJobDescription: _build_parsed_jd,
    ScreeningRubric: _build_rubric,
    ParsedResume: _build_parsed_resume,
    EvidenceMap: _build_evidence_map,
    FitAssessment: _build_fit_assessment,
    GapAnalysis: _build_gap_analysis,
    ResumeImprovementSuggestions: _build_suggestions,
    VerificationResult: _build_verification,
    ReportNarrative: _build_report_narrative,
}


class MockProvider:
    """Deterministic provider that returns schema-valid fixtures."""

    name = "mock"

    async def complete_structured(
        self,
        *,
        prompt: PromptSpec,
        schema: type[T],
        model: str,
        params: ModelParams,  # noqa: ARG002
        trace: TraceContext,
    ) -> T:
        """Return a deterministic fixture for the requested schema."""
        _ = params
        span = trace.start_span(name=f"mock:{schema.__name__}", kind="agent", model=model)
        await asyncio.sleep(0.001)
        builder = BUILDERS.get(schema)
        if builder is None:
            trace.end_span(span, usage=MOCK_USAGE.model_dump(), cost_usd=MOCK_COST_USD)
            raise ValueError(f"No mock builder registered for schema: {schema.__name__}")
        result = builder(prompt)
        trace.end_span(span, usage=MOCK_USAGE.model_dump(), cost_usd=MOCK_COST_USD)
        return schema.model_validate(result.model_dump())
