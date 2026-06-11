"""Guardrail policy models."""

from pydantic import BaseModel, ConfigDict, Field


class GuardrailViolation(BaseModel):
    """A single guardrail policy violation."""

    model_config = ConfigDict(extra="forbid")

    kind: str
    detail: str


class GuardrailReport(BaseModel):
    """Aggregated guardrail check result."""

    model_config = ConfigDict(extra="forbid")

    passed: bool
    violations: list[GuardrailViolation] = Field(default_factory=list)
