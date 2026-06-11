"""Prompt builder for report narrative generation."""

from app.ai.schemas import PromptSpec
from app.models.schemas import ReportWriterInput

SYSTEM = """You are a report writer. Produce a recruiter-style narrative summary.
Return JSON only matching ReportNarrative schema with a single 'narrative' field.
Use careful language. This is a simulated analysis based on the provided data.
Never claim to know why a candidate was rejected or guarantee interviews."""


def build(data: ReportWriterInput) -> PromptSpec:
    """Build the report writer prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=(
            f"Title: {data.title}\n"
            f"Fit score: {data.fit_score.model_dump_json()}\n"
            f"Gaps: {data.gaps.model_dump_json()}\n"
            f"Verification: {data.verification.model_dump_json()}"
        ),
    )
