"""Agent for resume coaching suggestions."""

from app.agents.base import BaseAgent
from app.ai.prompts import resume_coach as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import ResumeCoachInput, ResumeImprovementSuggestions


class ResumeCoachAgent(BaseAgent[ResumeCoachInput, ResumeImprovementSuggestions]):
    """Suggest evidence-grounded resume improvements."""

    task = AgentTask.COACH_RESUME
    output_schema = ResumeImprovementSuggestions

    def build_prompt(self, data: ResumeCoachInput) -> PromptSpec:
        """Build the resume coaching prompt."""
        return prompts.build(data)
