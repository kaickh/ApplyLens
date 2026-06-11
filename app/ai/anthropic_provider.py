"""Anthropic LLM provider (stub for M1, real implementation in M2)."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from app.ai.provider import ProviderError
from app.ai.schemas import PromptSpec
from app.core.config import Settings
from app.core.tracing import TraceContext

T = TypeVar("T", bound=BaseModel)


class AnthropicProvider:
    """Anthropic structured output provider."""

    name = "anthropic"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def complete_structured(
        self,
        *,
        prompt: PromptSpec,
        schema: type[T],
        model: str,
        trace: TraceContext,
    ) -> T:
        """Complete a structured request via Anthropic."""
        if not self._settings.anthropic_api_key:
            raise ProviderError("Anthropic provider not configured in M1; set ANTHROPIC_API_KEY")
        # M2: Implement Anthropic tool-use JSON response here.
        raise ProviderError("Anthropic provider not implemented until M2")
