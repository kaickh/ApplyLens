"""Tests for LLM cost estimation."""

from app.ai.pricing import estimate_cost
from app.ai.schemas import Usage


def test_estimate_cost_known_model() -> None:
    """Known models should return a positive cost estimate."""
    usage = Usage(prompt_tokens=1000, completion_tokens=500, total_tokens=1500)
    cost = estimate_cost("gpt-4o-mini", usage)
    assert cost > 0


def test_estimate_cost_unknown_model() -> None:
    """Unknown models should return zero cost without raising."""
    usage = Usage(prompt_tokens=1000, completion_tokens=500, total_tokens=1500)
    assert estimate_cost("unknown-model-xyz", usage) == 0.0
