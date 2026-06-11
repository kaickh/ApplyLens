"""OpenAI LLM provider (stub for M1, real implementation in M2)."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from app.ai.provider import ProviderError
from app.ai.schemas import PromptSpec
from app.core.config import Settings
from app.core.tracing import TraceContext

T = TypeVar("T", bound=BaseModel)


class OpenAIProvider:
    """OpenAI structured output provider."""

    name = "openai"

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
        """Complete a structured request via OpenAI."""
        if not self._settings.openai_api_key:
            raise ProviderError("OpenAI provider not configured in M1; set OPENAI_API_KEY")
        # M2: Implement OpenAI structured outputs API call here.
        raise ProviderError("OpenAI provider not implemented until M2")
