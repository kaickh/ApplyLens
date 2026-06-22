"""LLM provider protocol and parsing helpers."""

from __future__ import annotations

import json
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, ValidationError

from app.ai.schemas import ModelParams, PromptSpec
from app.core.tracing import TraceContext


class ProviderError(Exception):
    """Base exception for provider failures."""


class ProviderParseError(ProviderError):
    """Raised when provider output cannot be parsed into the target schema."""


def parse_into[T: BaseModel](raw: str, schema: type[T]) -> T:
    """Parse JSON text into a validated Pydantic model."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ProviderParseError(f"Invalid JSON from provider: {exc}") from exc
    try:
        return schema.model_validate(data)
    except ValidationError as exc:
        raise ProviderParseError(f"Schema validation failed: {exc}") from exc


@runtime_checkable
class LLMProvider(Protocol):
    """Protocol for structured LLM completion providers."""

    name: str

    async def complete_structured[T: BaseModel](
        self,
        *,
        prompt: PromptSpec,
        schema: type[T],
        model: str,
        params: ModelParams,
        trace: TraceContext,
    ) -> T:
        """Return a validated structured response for the given schema."""
        ...
