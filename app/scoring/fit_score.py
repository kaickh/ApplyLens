"""Deterministic fit score computation."""

from typing import Literal

from app.models.schemas import FitAssessment, FitScore, ScreeningRubric
from app.tools.scoring_tools import confidence_floor, level_to_base, normalize_weights


def _band_for_score(overall: float) -> Literal["strong", "moderate", "weak"]:
    """Map an overall score to a qualitative band."""
    if overall >= 70:
        return "strong"
    if overall >= 45:
        return "moderate"
    return "weak"


def compute_fit_score(rubric: ScreeningRubric, assessments: FitAssessment) -> FitScore:
    """Compute a weighted deterministic fit score from qualitative assessments."""
    weights = normalize_weights(rubric.criteria)
    assessment_by_id = {a.criterion_id: a for a in assessments.assessments}
    per_criterion: dict[str, float] = {}
    weighted_sum = 0.0

    for criterion_id, weight in weights.items():
        assessment = assessment_by_id.get(criterion_id)
        if assessment is None:
            score = 0.0
        else:
            base = level_to_base(assessment.fit)
            score = round(base * confidence_floor(assessment.confidence) * 100, 1)
        per_criterion[criterion_id] = score
        weighted_sum += weight * (score / 100)

    overall = round(weighted_sum * 100, 1)
    return FitScore(
        overall=overall,
        band=_band_for_score(overall),
        per_criterion=per_criterion,
    )
