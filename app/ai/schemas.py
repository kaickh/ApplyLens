"""Schemas for LLM request/response envelopes."""

from pydantic import BaseModel, ConfigDict


class Usage(BaseModel):
    """Token usage metadata from an LLM call."""

    model_config = ConfigDict(extra="forbid")

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class LLMResponse(BaseModel):
    """Raw LLM response envelope."""

    model_config = ConfigDict(extra="forbid")

    content: str
    model: str
    usage: Usage
    cost_usd: float = 0.0


class PromptSpec(BaseModel):
    """System and user prompt pair for an LLM call."""

    model_config = ConfigDict(extra="forbid")

    system: str
    user: str
