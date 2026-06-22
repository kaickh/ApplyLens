"""Anthropic LLM provider with tool-use structured outputs."""

from __future__ import annotations

import json
from typing import TypeVar

from pydantic import BaseModel

from app.ai.pricing import estimate_cost
from app.ai.provider import ProviderError, ProviderParseError, parse_into
from app.ai.schemas import ModelParams, PromptSpec, Usage
from app.core.config import Settings
from app.core.tracing import TraceContext

T = TypeVar("T", bound=BaseModel)


class AnthropicProvider:
    """Anthropic structured output provider via forced tool use."""

    name = "anthropic"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: object | None = None

    def _get_client(self) -> object:
        """Lazily construct the Anthropic async client."""
        if self._client is None:
            if not self._settings.anthropic_api_key:
                raise ProviderError("Anthropic provider not configured; set ANTHROPIC_API_KEY")
            from anthropic import AsyncAnthropic

            self._client = AsyncAnthropic(api_key=self._settings.anthropic_api_key)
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
        """Complete a structured request via Anthropic tool use."""
        client = self._get_client()
        span = trace.start_span(name=f"anthropic:{model}", kind="agent", model=model)
        tool = {
            "name": "emit",
            "description": "Return the structured result.",
            "input_schema": schema.model_json_schema(),
        }
        try:
            message = await client.messages.create(  # type: ignore[attr-defined]
                model=model,
                max_tokens=params.max_output_tokens,
                temperature=params.temperature,
                system=prompt.system,
                messages=[{"role": "user", "content": prompt.user}],
                tools=[tool],
                tool_choice={"type": "tool", "name": "emit"},
            )
            tool_input: dict[str, object] | None = None
            for block in message.content:
                if getattr(block, "type", None) == "tool_use":
                    tool_input = block.input
                    break
            if tool_input is None:
                raise ProviderParseError("Anthropic returned no tool_use block")
            result = parse_into(json.dumps(tool_input), schema)
            usage = Usage(
                prompt_tokens=message.usage.input_tokens,
                completion_tokens=message.usage.output_tokens,
                total_tokens=message.usage.input_tokens + message.usage.output_tokens,
            )
            cost = estimate_cost(model, usage)
            trace.end_span(span, usage=usage.model_dump(), cost_usd=cost)
            return result
        except ProviderParseError:
            trace.end_span(span)
            raise
        except Exception as exc:
            trace.end_span(span)
            if isinstance(exc, ProviderError):
                raise
            raise ProviderError(f"Anthropic request failed: {exc}") from exc
