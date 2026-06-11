"""Agent for analyzing resume gaps."""

from app.agents.base import BaseAgent
from app.ai.prompts import gap_analyzer as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import GapAnalysis, GapAnalyzerInput


class GapAnalyzerAgent(BaseAgent[GapAnalyzerInput, GapAnalysis]):
    """Identify weaknesses and missing evidence relative to the rubric."""

    task = AgentTask.ANALYZE_GAPS
    output_schema = GapAnalysis

    def build_prompt(self, data: GapAnalyzerInput) -> PromptSpec:
        """Build the gap analysis prompt."""
        return prompts.build(data)
