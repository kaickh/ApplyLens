"""Tests for the Anthropic provider with a fake client."""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.ai.anthropic_provider import AnthropicProvider
from app.ai.schemas import ModelParams, PromptSpec
from app.core.config import Settings
from app.core.tracing import TraceContext
from app.models.enums import Seniority
from app.models.schemas import ParsedJobDescription


def _fake_message() -> SimpleNamespace:
    """Build a fake Anthropic message with tool_use content."""
    tool_input = {
        "title": "Engineer",
        "requirements": ["Python"],
        "responsibilities": ["Build APIs"],
        "skills": ["Python"],
        "seniority": "senior",
        "domain": "Tech",
        "notes": "",
    }
    block = SimpleNamespace(type="tool_use", input=tool_input)
    usage = SimpleNamespace(input_tokens=120, output_tokens=80)
    return SimpleNamespace(content=[block], usage=usage)


@pytest.mark.asyncio
async def test_anthropic_provider_returns_parsed_schema() -> None:
    """AnthropicProvider should parse tool_use input into the target schema."""
    fake_client = MagicMock()
    fake_client.messages.create = AsyncMock(return_value=_fake_message())

    settings = Settings(anthropic_api_key="test-key", llm_provider="anthropic")
    provider = AnthropicProvider(settings)
    provider._client = fake_client

    trace = TraceContext()
    result = await provider.complete_structured(
        prompt=PromptSpec(system="sys", user="user"),
        schema=ParsedJobDescription,
        model="claude-3-5-sonnet-latest",
        params=ModelParams(),
        trace=trace,
    )

    assert result.title == "Engineer"
    assert result.seniority == Seniority.SENIOR
    assert len(trace.spans) == 1
    assert trace.spans[0].name == "anthropic:claude-3-5-sonnet-latest"
    assert trace.spans[0].cost_usd > 0


@pytest.mark.asyncio
async def test_anthropic_provider_raises_without_key() -> None:
    """AnthropicProvider should raise when API key is missing."""
    provider = AnthropicProvider(Settings(anthropic_api_key=None))
    trace = TraceContext()

    with pytest.raises(Exception, match="not configured"):
        await provider.complete_structured(
            prompt=PromptSpec(system="s", user="u"),
            schema=ParsedJobDescription,
            model="claude-3-5-sonnet-latest",
            params=ModelParams(),
            trace=trace,
        )
