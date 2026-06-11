"""Agent for verifying coaching suggestions."""

from app.agents.base import BaseAgent
from app.ai.prompts import verifier as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import VerificationResult, VerifierInput


class VerifierAgent(BaseAgent[VerifierInput, VerificationResult]):
    """Verify coaching suggestions for unsupported claims."""

    task = AgentTask.VERIFY
    output_schema = VerificationResult

    def build_prompt(self, data: VerifierInput) -> PromptSpec:
        """Build the verification prompt."""
        return prompts.build(data)
