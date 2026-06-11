"""Prompt builder for gap analysis."""

from app.ai.schemas import PromptSpec
from app.models.schemas import GapAnalyzerInput

SYSTEM = """You are a gap analysis agent. Identify weaknesses and missing evidence.
Return JSON only matching GapAnalysis schema. Base gaps only on provided assessments.
Use careful language; this is a simulated analysis."""


def build(data: GapAnalyzerInput) -> PromptSpec:
    """Build the gap analyzer prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Assessments:\n{data.assessments.model_dump_json()}\n\n"
            f"Fit score (reference only, do not recalculate):\n{data.fit_score.model_dump_json()}"
        ),
    )
