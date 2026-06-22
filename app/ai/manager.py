"""Provider-agnostic LLM manager that resolves tiers to provider calls."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from app.ai.provider import LLMProvider, ProviderError
from app.ai.schemas import PromptSpec
from app.ai.tiers import ModelTier, TierConfig
from app.core.tracing import TraceContext

T = TypeVar("T", bound=BaseModel)


class LLMManager:
    """Dispatches structured completions to provider adapters by tier."""

    def __init__(self, providers: dict[str, LLMProvider], tier_config: TierConfig) -> None:
        self._providers = providers
        self._tier_config = tier_config

    async def complete_structured(
        self,
        *,
        tier: ModelTier,
        prompt: PromptSpec,
        schema: type[T],
        trace: TraceContext,
    ) -> T:
        """Resolve a tier and delegate structured completion to the provider."""
        spec = self._tier_config.tiers[tier]
        provider = self._providers.get(spec.provider)
        if provider is None:
            raise ProviderError(f"No provider registered for: {spec.provider}")
        return await provider.complete_structured(
            prompt=prompt,
            schema=schema,
            model=spec.model,
            params=spec.params,
            trace=trace,
        )
