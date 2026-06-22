"""Prompt builder for screening rubric generation."""

from app.ai.prompts._common import schema_system
from app.ai.schemas import PromptSpec
from app.models.schemas import ParsedJobDescription, ScreeningRubric

INSTRUCTIONS = """You are a recruiter-style rubric generator. Create a likely screening
rubric from the parsed job description. Criterion weights must sum to 1.0. Use criterion_id
slugs like 'python-proficiency'. This is a simulated analysis; do not claim to know actual
employer criteria."""

FEW_SHOT = """{
  "criteria": [
    {
      "criterion_id": "python-proficiency",
      "name": "Python Proficiency",
      "description": "Depth of Python experience",
      "weight": 0.5,
      "rationale": "Core language for the role"
    },
    {
      "criterion_id": "communication",
      "name": "Communication",
      "description": "Clear technical communication",
      "weight": 0.5,
      "rationale": "Cross-functional collaboration"
    }
  ],
  "summary": "Likely screening rubric based on the provided job description"
}"""


def build(jd: ParsedJobDescription) -> PromptSpec:
    """Build the rubric generation prompt."""
    return PromptSpec(
        system=schema_system(ScreeningRubric, INSTRUCTIONS, few_shot=FEW_SHOT),
        user=f"Generate a screening rubric for:\n{jd.model_dump_json()}",
    )
