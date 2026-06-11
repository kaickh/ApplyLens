"""Agent for parsing resumes."""

from app.agents.base import BaseAgent
from app.ai.prompts import resume_parser as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import ParsedResume


class ResumeParserAgent(BaseAgent[str, ParsedResume]):
    """Extract structured resume content from raw text."""

    task = AgentTask.PARSE_RESUME
    output_schema = ParsedResume

    def build_prompt(self, data: str) -> PromptSpec:
        """Build the resume parsing prompt."""
        return prompts.build(data)
