"""Agent for parsing job descriptions."""

from app.agents.base import BaseAgent
from app.ai.prompts import job_description_parser as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import ParsedJobDescription


class JobDescriptionParserAgent(BaseAgent[str, ParsedJobDescription]):
    """Extract structured requirements from a job description."""

    task = AgentTask.PARSE_JD
    output_schema = ParsedJobDescription

    def build_prompt(self, data: str) -> PromptSpec:
        """Build the parsing prompt from raw job description text."""
        return prompts.build(data)
