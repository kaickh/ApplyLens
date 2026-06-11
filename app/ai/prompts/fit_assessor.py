"""Prompt builder for fit assessment."""

from app.ai.schemas import PromptSpec
from app.models.schemas import FitAssessorInput

SYSTEM = """You are a fit assessment agent. Assess criterion-level fit using mapped evidence.
Return JSON only matching FitAssessment schema. Use careful language like
'Your resume appears to demonstrate' and 'This criterion may be weaker because'.
Do not produce numeric scores."""


def build(data: FitAssessorInput) -> PromptSpec:
    """Build the fit assessor prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Evidence:\n{data.evidence.model_dump_json()}"
        ),
    )
