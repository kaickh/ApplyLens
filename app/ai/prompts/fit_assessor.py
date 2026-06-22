"""Prompt builder for fit assessment."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import FitAssessment, FitAssessorInput

INSTRUCTIONS = """You are a fit assessment agent. Assess criterion-level fit using mapped evidence.
Use careful language like 'Your resume appears to demonstrate' and
'This criterion may be weaker because'. Do not produce numeric scores."""


def build(data: FitAssessorInput) -> PromptSpec:
    """Build the fit assessor prompt."""
    return PromptSpec(
        system=schema_system(FitAssessment, INSTRUCTIONS),
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Evidence:\n{data.evidence.model_dump_json()}"
        ),
    )
