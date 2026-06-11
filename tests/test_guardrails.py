"""Tests for guardrails and guardrail tools."""

from app.core.constants import DISCLAIMER
from app.guardrails.input_guardrails import check_inputs
from app.guardrails.output_guardrails import check_report, enforce_disclaimer
from app.models.enums import FitLevel, VerificationStatus
from app.models.schemas import (
    CandidateReport,
    CriterionAssessment,
    EvidenceMap,
    FitAssessment,
    FitScore,
    GapAnalysis,
    ImprovementSuggestion,
    ResumeImprovementSuggestions,
    RubricCriterion,
    ScreeningRubric,
    VerificationResult,
)
from app.tools.guardrail_tools import contains_unsupported_claim, find_disallowed


def _sample_report(disclaimer: str = DISCLAIMER) -> CandidateReport:
    """Build a minimal candidate report for guardrail tests."""
    rubric = ScreeningRubric(
        criteria=[
            RubricCriterion(
                criterion_id="a",
                name="A",
                description="d",
                weight=1.0,
                rationale="r",
            )
        ],
        summary="s",
    )
    return CandidateReport(
        title="Test",
        fit_score=FitScore(overall=50.0, band="moderate"),
        rubric=rubric,
        evidence=EvidenceMap(),
        assessments=FitAssessment(
            assessments=[
                CriterionAssessment(
                    criterion_id="a",
                    fit=FitLevel.MODERATE,
                    confidence=0.7,
                    reasoning="r",
                )
            ]
        ),
        gaps=GapAnalysis(summary="s"),
        suggestions=ResumeImprovementSuggestions(),
        verification=VerificationResult(
            flags=[],
            overall=VerificationStatus.PASS,
            requires_human_review=False,
        ),
        narrative="This is a simulated analysis",
        disclaimer=disclaimer,
        trace_id="t1",
    )


def test_find_disallowed_phrase() -> None:
    """find_disallowed should detect prohibited phrases."""
    found = find_disallowed("This guarantees interviews for everyone")
    assert "This guarantees interviews" in found


def test_contains_unsupported_claim() -> None:
    """contains_unsupported_claim should flag ungrounded new claims."""
    suggestion = ImprovementSuggestion(
        target="t",
        original="",
        suggestion="s",
        introduces_new_claim=True,
        grounded_in=[],
    )
    assert contains_unsupported_claim(suggestion) is True


def test_input_guardrails_empty() -> None:
    """Empty inputs should fail input guardrails."""
    report = check_inputs("", "")
    assert report.passed is False


def test_enforce_disclaimer() -> None:
    """enforce_disclaimer should inject the mandatory disclaimer."""
    report = enforce_disclaimer(_sample_report(disclaimer=""))
    assert DISCLAIMER in report.disclaimer


def test_output_guardrails_pass() -> None:
    """Valid report should pass output guardrails."""
    report = check_report(_sample_report())
    assert report.passed is True


def test_output_guardrails_disallowed() -> None:
    """Report with disallowed phrase should fail output guardrails."""
    report = _sample_report()
    report = report.model_copy(update={"narrative": "This guarantees interviews"})
    result = check_report(report)
    assert result.passed is False
