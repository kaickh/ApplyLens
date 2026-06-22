"""Token pricing helpers for LLM cost estimation."""

from app.ai.schemas import Usage

# USD per 1K input tokens, USD per 1K output tokens
MODEL_PRICING: dict[str, tuple[float, float]] = {
    "gpt-4o-mini": (0.00015, 0.0006),
    "gpt-4o": (0.0025, 0.01),
    "claude-3-5-sonnet-latest": (0.003, 0.015),
    "claude-3-5-haiku-latest": (0.0008, 0.004),
}


def estimate_cost(model: str, usage: Usage) -> float:
    """Estimate USD cost for a completion from token usage."""
    rates = MODEL_PRICING.get(model)
    if rates is None:
        return 0.0
    input_rate, output_rate = rates
    input_cost = (usage.prompt_tokens / 1000.0) * input_rate
    output_cost = (usage.completion_tokens / 1000.0) * output_rate
    return round(input_cost + output_cost, 6)
