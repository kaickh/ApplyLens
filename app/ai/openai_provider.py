"""OpenAI LLM provider with structured outputs."""

from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from app.ai.pricing import estimate_cost
from app.ai.provider import ProviderError, ProviderParseError
from app.ai.schemas import ModelParams, PromptSpec, Usage
from app.core.config import Settings
from app.core.tracing import TraceContext

T = TypeVar("T", bound=BaseModel)


class OpenAIProvider:
    """OpenAI structured output provider."""

    name = "openai"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: object | None = None

    def _get_client(self) -> object:
        """Lazily construct the OpenAI async client."""
        if self._client is None:
            if not self._settings.openai_api_key:
                raise ProviderError("OpenAI provider not configured; set OPENAI_API_KEY")
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=self._settings.openai_api_key)
        return self._client

    async def complete_structured(
        self,
        *,
        prompt: PromptSpec,
        schema: type[T],
        model: str,
        params: ModelParams,
        trace: TraceContext,
    ) -> T:
        """Complete a structured request via OpenAI."""
        client = self._get_client()
        span = trace.start_span(name=f"openai:{model}", kind="agent", model=model)
        try:
            completion = await client.beta.chat.completions.parse(  # type: ignore[attr-defined]
                model=model,
                messages=[
                    {"role": "system", "content": prompt.system},
                    {"role": "user", "content": prompt.user},
                ],
                response_format=schema,
                temperature=params.temperature,
                max_tokens=params.max_output_tokens,
            )
            parsed = completion.choices[0].message.parsed
            if parsed is None:
                raise ProviderParseError("OpenAI returned no parsed structured output")
            raw_usage = completion.usage
            usage = Usage(
                prompt_tokens=raw_usage.prompt_tokens or 0,
                completion_tokens=raw_usage.completion_tokens or 0,
                total_tokens=raw_usage.total_tokens or 0,
            )
            cost = estimate_cost(model, usage)
            trace.end_span(span, usage=usage.model_dump(), cost_usd=cost)
            return parsed
        except ProviderParseError:
            trace.end_span(span)
            raise
        except Exception as exc:
            trace.end_span(span)
            if isinstance(exc, ProviderError):
                raise
            raise ProviderError(f"OpenAI request failed: {exc}") from exc
