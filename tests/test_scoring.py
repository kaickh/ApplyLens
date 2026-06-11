"""Tests for deterministic scoring."""

from app.models.enums import FitLevel
from app.models.schemas import CriterionAssessment, FitAssessment, RubricCriterion, ScreeningRubric
from app.scoring.fit_score import compute_fit_score


def test_compute_fit_score_deterministic() -> None:
    """Fit score computation should be deterministic for fixed inputs."""
    rubric = ScreeningRubric(
        criteria=[
            RubricCriterion(
                criterion_id="a",
                name="A",
                description="d",
                weight=0.5,
                rationale="r",
            ),
            RubricCriterion(
                criterion_id="b",
                name="B",
                description="d",
                weight=0.5,
                rationale="r",
            ),
        ],
        summary="s",
    )
    assessments = FitAssessment(
        assessments=[
            CriterionAssessment(
                criterion_id="a",
                fit=FitLevel.STRONG,
                confidence=1.0,
                reasoning="r",
            ),
            CriterionAssessment(
                criterion_id="b",
                fit=FitLevel.MISSING,
                confidence=0.8,
                reasoning="r",
            ),
        ]
    )
    score = compute_fit_score(rubric, assessments)
    assert score.overall == 50.0
    assert score.per_criterion["a"] == 100.0
    assert score.per_criterion["b"] == 0.0
    assert score.band == "moderate"
