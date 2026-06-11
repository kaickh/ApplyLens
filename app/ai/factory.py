"""Factory for constructing LLM providers from settings."""

from app.ai.anthropic_provider import AnthropicProvider
from app.ai.mock_provider import MockProvider
from app.ai.openai_provider import OpenAIProvider
from app.ai.provider import LLMProvider
from app.core.config import Settings


def build_provider(settings: Settings) -> LLMProvider:
    """Build the configured LLM provider implementation."""
    if settings.llm_provider == "openai":
        return OpenAIProvider(settings)
    if settings.llm_provider == "anthropic":
        return AnthropicProvider(settings)
    return MockProvider()
