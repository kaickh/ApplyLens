"""Guardrail detection helpers."""

from app.core.constants import DISALLOWED_PHRASES
from app.models.schemas import ImprovementSuggestion


def find_disallowed(text: str) -> list[str]:
    """Return disallowed phrases found in the given text."""
    lowered = text.lower()
    return [phrase for phrase in DISALLOWED_PHRASES if phrase.lower() in lowered]


def contains_unsupported_claim(suggestion: ImprovementSuggestion) -> bool:
    """Return True when a suggestion introduces a claim without grounding."""
    return suggestion.introduces_new_claim and not suggestion.grounded_in
