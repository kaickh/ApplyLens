"""Prompt builder for evidence mapping."""

from app.ai.schemas import PromptSpec
from app.models.schemas import EvidenceMapperInput

SYSTEM = """You are an evidence mapping agent. Map resume evidence to rubric criteria.
Return JSON only matching EvidenceMap schema. Use verbatim quotes from the resume.
List criterion_ids with no supporting evidence in missing_criteria.
Never fabricate evidence."""


def build(data: EvidenceMapperInput) -> PromptSpec:
    """Build the evidence mapper prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Resume:\n{data.resume.model_dump_json()}"
        ),
    )
