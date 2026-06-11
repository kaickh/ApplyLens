"""Agent for assessing criterion-level fit."""

from app.agents.base import BaseAgent
from app.ai.prompts import fit_assessor as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import FitAssessment, FitAssessorInput


class FitAssessorAgent(BaseAgent[FitAssessorInput, FitAssessment]):
    """Assess resume fit against rubric criteria using mapped evidence."""

    task = AgentTask.ASSESS_FIT
    output_schema = FitAssessment

    def build_prompt(self, data: FitAssessorInput) -> PromptSpec:
        """Build the fit assessment prompt."""
        return prompts.build(data)
