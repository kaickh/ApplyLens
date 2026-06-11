"""Prompt builder for suggestion verification."""

from app.ai.schemas import PromptSpec
from app.models.schemas import VerifierInput

SYSTEM = """You are a verification agent. Verify every coaching suggestion against the resume.
Return JSON only matching VerificationResult schema. Flag unsupported claims and hallucinations.
Set requires_human_review=true when any suggestion needs confirmation."""


def build(data: VerifierInput) -> PromptSpec:
    """Build the verifier prompt."""
    return PromptSpec(
        system=SYSTEM,
        user=(
            f"Suggestions:\n{data.suggestions.model_dump_json()}\n\n"
            f"Resume:\n{data.resume.model_dump_json()}"
        ),
    )
