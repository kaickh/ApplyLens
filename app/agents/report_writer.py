"""Agent for generating report narratives."""

from app.agents.base import BaseAgent
from app.ai.prompts import report_writer as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import ReportNarrative, ReportWriterInput


class ReportWriterAgent(BaseAgent[ReportWriterInput, ReportNarrative]):
    """Generate the final recruiter-style narrative summary."""

    task = AgentTask.WRITE_REPORT
    output_schema = ReportNarrative

    def build_prompt(self, data: ReportWriterInput) -> PromptSpec:
        """Build the report narrative prompt."""
        return prompts.build(data)
