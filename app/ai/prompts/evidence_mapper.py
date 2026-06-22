"""Prompt builder for evidence mapping."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import EvidenceMap, EvidenceMapperInput

INSTRUCTIONS = """You are an evidence mapping agent. Map resume evidence to rubric criteria.
Use verbatim quotes from the resume. List criterion_ids with no supporting evidence in
missing_criteria. Never fabricate evidence."""

FEW_SHOT = """{
  "mapped": [
    {
      "criterion_id": "python-proficiency",
      "quote": "Built Python microservices handling 10k req/s",
      "source": "experience[0].bullets[0]",
      "relevance": 0.9
    }
  ],
  "missing_criteria": ["system-design"]
}"""


def build(data: EvidenceMapperInput) -> PromptSpec:
    """Build the evidence mapper prompt."""
    return PromptSpec(
        system=schema_system(EvidenceMap, INSTRUCTIONS, few_shot=FEW_SHOT),
        user=(
            f"Rubric:\n{data.rubric.model_dump_json()}\n\n"
            f"Resume:\n{data.resume.model_dump_json()}"
        ),
    )
