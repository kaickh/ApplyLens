"""Prompt builder for gap analysis."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import GapAnalysis, GapAnalyzerInput

INSTRUCTIONS = """You are a gap analysis agent. Identify weaknesses and missing evidence.
Base gaps only on provided assessments. Use careful language; this is a simulated analysis."""


def build(data: GapAnalyzerInput) -> PromptSpec:
    """Build the gap analyzer prompt."""
    return PromptSpec(
        system=schema_system(GapAnalysis, INSTRUCTIONS),
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Assessments:\n{data.assessments.model_dump_json()}\n\n"
            f"Fit score (reference only, do not recalculate):\n{data.fit_score.model_dump_json()}"
        ),
    )
