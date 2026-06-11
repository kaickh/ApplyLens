"""Tests for domain schemas and tracing."""

import time

from app.core.constants import DISCLAIMER
from app.core.tracing import TraceContext
from app.models.enums import FitLevel, Seniority, VerificationStatus
from app.models.schemas import (
    CandidateReport,
    CriterionAssessment,
    EvidenceItem,
    EvidenceMap,
    FitAssessment,
    FitScore,
    Gap,
    GapAnalysis,
    ImprovementSuggestion,
    ParsedJobDescription,
    ParsedResume,
    ResumeExperience,
    ResumeImprovementSuggestions,
    RubricCriterion,
    ScreeningRubric,
    VerificationFlag,
    VerificationResult,
)


def test_trace_context_span_duration() -> None:
    """TraceContext should compute span duration on end."""
    trace = TraceContext()
    span = trace.start_span("test", kind="node")
    time.sleep(0.01)
    trace.end_span(span)
    assert span.duration_ms is not None
    assert span.duration_ms > 0
    assert trace.total_duration_ms() > 0


def test_rubric_weight_normalization() -> None:
    """ScreeningRubric should normalize weights to sum to 1.0."""
    rubric = ScreeningRubric(
        criteria=[
            RubricCriterion(
                criterion_id="a",
                name="A",
                description="d",
                weight=0.3,
                rationale="r",
            ),
            RubricCriterion(
                criterion_id="b",
                name="B",
                description="d",
                weight=0.3,
                rationale="r",
            ),
        ],
        summary="s",
    )
    total = sum(c.weight for c in rubric.criteria)
    assert abs(total - 1.0) < 0.01


def test_minimal_models_construct() -> None:
    """All core models should construct from minimal valid data."""
    jd = ParsedJobDescription(
        title="Engineer",
        requirements=["req"],
        responsibilities=["resp"],
        skills=["Python"],
        seniority=Seniority.SENIOR,
        domain="Tech",
    )
    rubric = ScreeningRubric(
        criteria=[
            RubricCriterion(
                criterion_id="python",
                name="Python",
                description="d",
                weight=1.0,
                rationale="r",
            )
        ],
        summary="s",
    )
    _resume = ParsedResume(
        experience=[
            ResumeExperience(
                company="Co",
                role="Eng",
                start="2020",
                end="2024",
                bullets=["did stuff"],
            )
        ]
    )
    evidence = EvidenceMap(
        mapped=[
            EvidenceItem(
                criterion_id="python",
                quote="did stuff",
                source="experience[0].bullets[0]",
                relevance=0.9,
            )
        ]
    )
    assessments = FitAssessment(
        assessments=[
            CriterionAssessment(
                criterion_id="python",
                fit=FitLevel.STRONG,
                confidence=0.9,
                reasoning="good",
                evidence_refs=["experience[0].bullets[0]"],
            )
        ]
    )
    fit_score = FitScore(overall=90.0, band="strong", per_criterion={"python": 90.0})
    gaps = GapAnalysis(
        gaps=[Gap(criterion_id="python", severity="low", description="d", impact="i")],
        summary="s",
    )
    suggestions = ResumeImprovementSuggestions(
        suggestions=[
            ImprovementSuggestion(
                target="t",
                original="o",
                suggestion="s",
                grounded_in=["experience[0].bullets[0]"],
            )
        ]
    )
    verification = VerificationResult(
        flags=[
            VerificationFlag(
                suggestion_index=0,
                status=VerificationStatus.PASS,
                reason="ok",
            )
        ],
        overall=VerificationStatus.PASS,
        requires_human_review=False,
    )
    report = CandidateReport(
        title=jd.title,
        fit_score=fit_score,
        rubric=rubric,
        evidence=evidence,
        assessments=assessments,
        gaps=gaps,
        suggestions=suggestions,
        verification=verification,
        narrative="n",
        disclaimer=DISCLAIMER,
        trace_id="abc",
    )
    assert report.title == "Engineer"
