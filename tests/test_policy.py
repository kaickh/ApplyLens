"""Tests for task tier policy."""

from app.ai.policy import DEFAULT_TASK_TIERS, TaskTierPolicy
from app.ai.tiers import ModelTier
from app.models.enums import AgentTask


def test_default_task_tier_mapping() -> None:
    """TaskTierPolicy should map every agent task to a tier."""
    policy = TaskTierPolicy()
    for task, expected_tier in DEFAULT_TASK_TIERS.items():
        assert policy.select(task) == expected_tier


def test_policy_override_wins() -> None:
    """Explicit overrides should replace default tier mappings."""
    policy = TaskTierPolicy(overrides={AgentTask.PARSE_JD: ModelTier.THINKING})
    assert policy.select(AgentTask.PARSE_JD) == ModelTier.THINKING
    assert policy.select(AgentTask.PARSE_RESUME) == ModelTier.WEAK
