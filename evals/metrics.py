"""Evaluation metrics for workflow outputs."""

from app.core.constants import DISCLAIMER
from app.models.schemas import CandidateReport
from app.tools.guardrail_tools import contains_unsupported_claim


def structured_validity(report: CandidateReport) -> float:
    """Return 1.0 when the report has all required structured sections populated."""
    checks = [
        bool(report.title),
        bool(report.rubric.criteria),
        bool(report.assessments.assessments),
        report.fit_score.overall >= 0,
        bool(report.disclaimer),
        bool(report.narrative),
    ]
    return sum(checks) / len(checks)


def evidence_precision(report: CandidateReport) -> float:
    """Fraction of mapped evidence referencing valid rubric criterion ids."""
    valid_ids = {c.criterion_id for c in report.rubric.criteria}
    if not report.evidence.mapped:
        return 1.0
    valid = sum(1 for item in report.evidence.mapped if item.criterion_id in valid_ids)
    return valid / len(report.evidence.mapped)


def evidence_recall(report: CandidateReport) -> float:
    """Fraction of rubric criteria with at least one evidence item."""
    if not report.rubric.criteria:
        return 1.0
    covered = {item.criterion_id for item in report.evidence.mapped}
    return len(covered) / len(report.rubric.criteria)


def hallucination_rate(report: CandidateReport) -> float:
    """Share of suggestions that introduce unsupported claims."""
    if not report.suggestions.suggestions:
        return 0.0
    unsupported = sum(
        1 for s in report.suggestions.suggestions if contains_unsupported_claim(s)
    )
    return unsupported / len(report.suggestions.suggestions)


def completion(report: CandidateReport) -> bool:
    """Return True when the report meets minimum completion criteria."""
    return (
        structured_validity(report) >= 0.8
        and DISCLAIMER in report.disclaimer
        and len(report.rubric.criteria) >= 1
    )
