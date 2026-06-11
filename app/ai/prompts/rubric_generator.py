"""Prompt builder for screening rubric generation."""

from app.ai.schemas import PromptSpec
from app.models.schemas import ParsedJobDescription

SYSTEM = """You are a recruiter-style rubric generator. Create a likely screening rubric
from the parsed job description. Return JSON only matching ScreeningRubric schema.
Criterion weights must sum to 1.0. Use criterion_id slugs like 'python-proficiency'.
This is a simulated analysis; do not claim to know actual employer criteria."""


def build(jd: ParsedJobDescription) -> PromptSpec:
    """Build the rubric generation prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=f"Generate a screening rubric for:\n{jd.model_dump_json()}",
    )
