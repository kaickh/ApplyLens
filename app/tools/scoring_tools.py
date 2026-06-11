"""Pure scoring helper functions."""

from app.models.enums import FitLevel
from app.models.schemas import RubricCriterion


def level_to_base(level: FitLevel) -> float:
    """Map a qualitative fit level to a base score multiplier."""
    mapping = {
        FitLevel.STRONG: 1.0,
        FitLevel.MODERATE: 0.6,
        FitLevel.WEAK: 0.3,
        FitLevel.MISSING: 0.0,
    }
    return mapping[level]


def normalize_weights(criteria: list[RubricCriterion]) -> dict[str, float]:
    """Return criterion_id to normalized weight mapping."""
    total = sum(c.weight for c in criteria)
    if total <= 0:
        equal = 1.0 / len(criteria) if criteria else 0.0
        return {c.criterion_id: equal for c in criteria}
    return {c.criterion_id: c.weight / total for c in criteria}


def confidence_floor(confidence: float) -> float:
    """Apply a minimum confidence floor for scoring dampening."""
    return max(0.5, confidence)
