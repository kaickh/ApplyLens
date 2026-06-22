"""Tests for the LLM manager."""

import pytest

from app.ai.manager import LLMManager
from app.ai.mock_provider import MockProvider
from app.ai.provider import ProviderError
from app.ai.schemas import PromptSpec
from app.ai.tiers import ModelTier, mock_tier_config
from app.core.tracing import TraceContext
from app.models.schemas import ParsedJobDescription, ScreeningRubric


@pytest.mark.asyncio
async def test_manager_dispatches_mock_for_all_tiers() -> None:
    """LLMManager should return valid schemas for every tier via mock provider."""
    manager = LLMManager(providers={"mock": MockProvider()}, tier_config=mock_tier_config())
    trace = TraceContext()
    prompt = PromptSpec(system="s", user="test input " * 50)

    for tier in ModelTier:
        result = await manager.complete_structured(
            tier=tier,
            prompt=prompt,
            schema=ParsedJobDescription,
            trace=trace,
        )
        assert isinstance(result, ParsedJobDescription)


@pytest.mark.asyncio
async def test_manager_raises_when_provider_missing() -> None:
    """LLMManager should raise when the tier's provider is not registered."""
    manager = LLMManager(providers={}, tier_config=mock_tier_config())
    trace = TraceContext()
    prompt = PromptSpec(system="s", user="test")

    with pytest.raises(ProviderError, match="No provider registered"):
        await manager.complete_structured(
            tier=ModelTier.WEAK,
            prompt=prompt,
            schema=ScreeningRubric,
            trace=trace,
        )
