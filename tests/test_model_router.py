"""Tests for model routing."""

from app.ai.model_router import ModelRouter
from app.models.enums import AgentTask


def test_model_router_defaults() -> None:
    """ModelRouter should return expected default models per task."""
    router = ModelRouter()
    assert router.select(AgentTask.PARSE_JD) == "gpt-4o-mini"
    assert router.select(AgentTask.GENERATE_RUBRIC) == "gpt-4o"
    assert router.select(AgentTask.COACH_RESUME) == "gpt-4o"
    assert router.select(AgentTask.VERIFY) == "gpt-4o"


def test_model_router_override() -> None:
    """ModelRouter should accept task overrides."""
    router = ModelRouter(overrides={AgentTask.PARSE_JD: "custom-model"})
    assert router.select(AgentTask.PARSE_JD) == "custom-model"
