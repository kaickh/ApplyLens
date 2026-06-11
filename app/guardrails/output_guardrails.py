"""Output validation guardrails."""

from app.core.constants import DISCLAIMER
from app.guardrails.policy import GuardrailReport, GuardrailViolation
from app.models.enums import VerificationStatus
from app.models.schemas import CandidateReport
from app.tools.guardrail_tools import find_disallowed


def check_report(report: CandidateReport) -> GuardrailReport:
    """Validate a candidate report for policy compliance."""
    violations: list[GuardrailViolation] = []
    searchable = report.model_dump_json()

    for phrase in find_disallowed(searchable):
        violations.append(
            GuardrailViolation(
                kind="disallowed_phrase",
                detail=f"Found disallowed phrase: {phrase}",
            )
        )

    if DISCLAIMER not in report.disclaimer:
        violations.append(
            GuardrailViolation(kind="missing_disclaimer", detail="Mandatory disclaimer missing")
        )

    needs_review = report.verification.requires_human_review
    has_confirmation = any(
        f.status == VerificationStatus.NEEDS_CONFIRMATION for f in report.verification.flags
    )
    if needs_review and not has_confirmation:
        violations.append(
            GuardrailViolation(
                kind="verification_inconsistent",
                detail="Human review required but no confirmation flags present",
            )
        )

    return GuardrailReport(passed=len(violations) == 0, violations=violations)


def enforce_disclaimer(report: CandidateReport) -> CandidateReport:
    """Ensure the report includes the mandatory disclaimer."""
    if DISCLAIMER in report.disclaimer:
        return report
    return report.model_copy(update={"disclaimer": DISCLAIMER})
