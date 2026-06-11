"""Prompt builder for resume parsing."""

from app.ai.schemas import PromptSpec

SYSTEM = """You are a resume parser. Extract structured experience, skills, projects, and education.
Return JSON only matching ParsedResume schema. Use only information present in the resume.
Never invent experience or achievements."""


def build(resume: str) -> PromptSpec:
    """Build the resume parser prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=f"Parse this resume:\n\n{resume}",
    )
