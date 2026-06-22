"""Prompt builder for suggestion verification."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import VerificationResult, VerifierInput

INSTRUCTIONS = """You are a verification agent. Verify every coaching suggestion against the resume.
Flag unsupported claims and hallucinations. Set requires_human_review=true when any suggestion
needs confirmation."""

FEW_SHOT = """{
  "flags": [
    {
      "suggestion_index": 0,
      "status": "pass",
      "reason": "Suggestion is grounded in existing resume evidence"
    },
    {
      "suggestion_index": 1,
      "status": "needs_confirmation",
      "reason": "This recommendation requires confirmation; it introduces a new claim"
    }
  ],
  "overall": "needs_confirmation",
  "requires_human_review": true
}"""


def build(data: VerifierInput) -> PromptSpec:
    """Build the verifier prompt."""
    return PromptSpec(
        system=schema_system(VerificationResult, INSTRUCTIONS, few_shot=FEW_SHOT),
        user=(
            f"Suggestions:\n{data.suggestions.model_dump_json()}\n\n"
            f"Resume:\n{data.resume.model_dump_json()}"
        ),
    )
