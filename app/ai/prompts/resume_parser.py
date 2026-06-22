"""Prompt builder for resume parsing."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import ParsedResume

INSTRUCTIONS = """You are a resume parser. Extract structured experience, skills,
projects, and education. Use only information present in the resume.
Never invent experience or achievements."""


def build(resume: str) -> PromptSpec:
    """Build the resume parser prompt."""
    return PromptSpec(
        system=schema_system(ParsedResume, INSTRUCTIONS),
        user=f"Parse this resume:\n\n{resume}",
    )
