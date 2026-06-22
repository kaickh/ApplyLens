"""Tests for the OpenAI provider with a fake client."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.ai.openai_provider import OpenAIProvider
from app.ai.schemas import ModelParams, PromptSpec
from app.core.config import Settings
from app.core.tracing import TraceContext
from app.models.enums import Seniority
from app.models.schemas import ParsedJobDescription


def _fake_completion(parsed: ParsedJobDescription) -> SimpleNamespace:
    """Build a fake OpenAI completion response."""
    usage = SimpleNamespace(prompt_tokens=100, completion_tokens=50, total_tokens=150)
    message = SimpleNamespace(parsed=parsed)
    choice = SimpleNamespace(message=message)
    return SimpleNamespace(choices=[choice], usage=usage)


@pytest.mark.asyncio
async def test_openai_provider_returns_parsed_schema() -> None:
    """OpenAIProvider should return parsed schema and record span with cost."""
    expected = ParsedJobDescription(
        title="Engineer",
        requirements=["Python"],
        responsibilities=["Build APIs"],
        skills=["Python"],
        seniority=Seniority.SENIOR,
        domain="Tech",
    )
    fake_client = MagicMock()
    fake_client.beta.chat.completions.parse = AsyncMock(return_value=_fake_completion(expected))

    settings = Settings(openai_api_key="test-key", llm_provider="openai")
    provider = OpenAIProvider(settings)
    provider._client = fake_client

    trace = TraceContext()
    result = await provider.complete_structured(
        prompt=PromptSpec(system="sys", user="user"),
        schema=ParsedJobDescription,
        model="gpt-4o-mini",
        params=ModelParams(),
        trace=trace,
    )

    assert result.title == "Engineer"
    assert len(trace.spans) == 1
    assert trace.spans[0].name == "openai:gpt-4o-mini"
    assert trace.spans[0].cost_usd > 0


@pytest.mark.asyncio
async def test_openai_provider_raises_without_key() -> None:
    """OpenAIProvider should raise when API key is missing."""
    provider = OpenAIProvider(Settings(openai_api_key=None))
    trace = TraceContext()

    with pytest.raises(Exception, match="not configured"):
        await provider.complete_structured(
            prompt=PromptSpec(system="s", user="u"),
            schema=ParsedJobDescription,
            model="gpt-4o-mini",
            params=ModelParams(),
            trace=trace,
        )
