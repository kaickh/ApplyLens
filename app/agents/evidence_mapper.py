"""Agent for mapping resume evidence to rubric criteria."""

from app.agents.base import BaseAgent
from app.ai.prompts import evidence_mapper as prompts
from app.ai.schemas import PromptSpec
from app.models.enums import AgentTask
from app.models.schemas import EvidenceMap, EvidenceMapperInput


class EvidenceMapperAgent(BaseAgent[EvidenceMapperInput, EvidenceMap]):
    """Map resume evidence to screening rubric criteria."""

    task = AgentTask.MAP_EVIDENCE
    output_schema = EvidenceMap

    def build_prompt(self, data: EvidenceMapperInput) -> PromptSpec:
        """Build the evidence mapping prompt."""
        return prompts.build(data)
