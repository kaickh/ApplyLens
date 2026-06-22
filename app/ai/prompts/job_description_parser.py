"""Prompt builder for job description parsing."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import ParsedJobDescription

INSTRUCTIONS = """You are a job description parser. Extract structured requirements from the text.
Use careful language. This is a simulated analysis based only on the provided text.
Never invent requirements not present in the job description."""


def build(job_description: str) -> PromptSpec:
    """Build the job description parser prompt."""
    return PromptSpec(
        system=schema_system(ParsedJobDescription, INSTRUCTIONS),
        user=f"Parse this job description:\n\n{job_description}",
    )
