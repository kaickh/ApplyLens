"""Validation helpers for workflow artifacts."""

from app.core.constants import DISCLAIMER
from app.models.schemas import EvidenceMap, ScreeningRubric


def validate_evidence_against_rubric(
    evidence: EvidenceMap,
    rubric: ScreeningRubric,
) -> list[str]:
    """Return criterion_ids in evidence that are not present in the rubric."""
    valid_ids = {c.criterion_id for c in rubric.criteria}
    invalid = {item.criterion_id for item in evidence.mapped} - valid_ids
    invalid |= set(evidence.missing_criteria) - valid_ids
    return sorted(invalid)


def ensure_disclaimer(text: str) -> str:
    """Ensure the mandatory disclaimer is present in text."""
    if DISCLAIMER in text:
        return text
    return f"{text}\n\n{DISCLAIMER}"
