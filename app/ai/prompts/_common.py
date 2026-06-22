"""Shared prompt fragments for structured agent outputs."""

import json

from pydantic import BaseModel

RAI_CONSTRAINTS = """Responsible AI constraints:
- Use careful language: "Likely screening rubric", "Based on the provided job description",
  "Your resume appears to demonstrate", "This criterion may be weaker because",
  "This recommendation requires confirmation", "This is a simulated analysis".
- Never use: "This is why you were rejected", "This guarantees interviews", "This bypasses ATS",
  "Add fake experience", "Invent this achievement", "The recruiter rejected you because".
- Never fabricate experience, achievements, or requirements not present in the inputs."""

JSON_OUTPUT_RULE = (
    "Return ONLY a JSON object matching this schema — no prose, no markdown fences."
)


def schema_system(schema: type[BaseModel], instructions: str, *, few_shot: str = "") -> str:
    """Build a system prompt with embedded JSON schema and RAI constraints."""
    schema_json = json.dumps(schema.model_json_schema(), indent=2)
    parts = [instructions, JSON_OUTPUT_RULE, f"Output JSON schema:\n{schema_json}", RAI_CONSTRAINTS]
    if few_shot:
        parts.append(f"Example:\n{few_shot}")
    return "\n\n".join(parts)
