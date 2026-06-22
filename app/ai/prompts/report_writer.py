"""Prompt builder for report narrative generation."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import ReportNarrative, ReportWriterInput

INSTRUCTIONS = """You are a report writer. Produce a recruiter-style narrative summary.
Use careful language. This is a simulated analysis based on the provided data.
Never claim to know why a candidate was rejected or guarantee interviews."""


def build(data: ReportWriterInput) -> PromptSpec:
    """Build the report writer prompt."""
    return PromptSpec(
        system=schema_system(ReportNarrative, INSTRUCTIONS),
        user=(
            f"Title: {data.title}\n"
            f"Fit score: {data.fit_score.model_dump_json()}\n"
            f"Gaps: {data.gaps.model_dump_json()}\n"
            f"Verification: {data.verification.model_dump_json()}"
        ),
    )
