"""Agent for generating screening rubrics."""

from app.agents.base import BaseAgent
from app.ai.prompts import rubric_generator as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import ParsedJobDescription, ScreeningRubric


class RubricGeneratorAgent(BaseAgent[ParsedJobDescription, ScreeningRubric]):
    """Generate a likely screening rubric from a parsed job description."""

    task = AgentTask.GENERATE_RUBRIC
    output_schema = ScreeningRubric

    def build_prompt(self, data: ParsedJobDescription) -> PromptSpec:
        """Build the rubric generation prompt."""
        return prompts.build(data)
