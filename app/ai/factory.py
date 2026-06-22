"""Factory for constructing LLM managers from settings."""

from app.ai.anthropic_provider import AnthropicProvider
from app.ai.manager import LLMManager
from app.ai.mock_provider import MockProvider
from app.ai.openai_provider import OpenAIProvider
from app.ai.provider import LLMProvider
from app.ai.tiers import TierConfig, load_tier_config, mock_tier_config
from app.core.config import Settings


def _build_live_providers(settings: Settings, tier_config: TierConfig) -> dict[str, LLMProvider]:
    """Instantiate only the provider adapters referenced by tier config."""
    needed = {spec.provider for spec in tier_config.tiers.values()}
    providers: dict[str, LLMProvider] = {}
    if "openai" in needed:
        providers["openai"] = OpenAIProvider(settings)
    if "anthropic" in needed:
        providers["anthropic"] = AnthropicProvider(settings)
    if "mock" in needed:
        providers["mock"] = MockProvider()
    return providers


def build_manager(settings: Settings) -> LLMManager:
    """Build the configured LLM manager with tier routing."""
    if settings.llm_provider == "mock":
        return LLMManager(providers={"mock": MockProvider()}, tier_config=mock_tier_config())
    tier_config = load_tier_config(settings.models_config_path)
    providers = _build_live_providers(settings, tier_config)
    return LLMManager(providers=providers, tier_config=tier_config)
