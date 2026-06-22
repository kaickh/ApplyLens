"""Prompt builder for resume coaching."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import ResumeCoachInput, ResumeImprovementSuggestions

INSTRUCTIONS = """You are a resume coaching agent. Suggest evidence-grounded improvements.
Never invent experience. Set introduces_new_claim=true when suggesting new claims.
Mark suggestions requiring confirmation appropriately."""


def build(data: ResumeCoachInput) -> PromptSpec:
    """Build the resume coach prompt."""
    return PromptSpec(
        system=schema_system(ResumeImprovementSuggestions, INSTRUCTIONS),
        user=(
            f"Gaps:\n{data.gaps.model_dump_json()}\n\n"
            f"Resume:\n{data.resume.model_dump_json()}\n\n"
            f"Evidence:\n{data.evidence.model_dump_json()}"
        ),
    )
