"""Task-specific model routing for agent workloads."""

from app.models.enums import AgentTask

DEFAULT_MODEL_MAP: dict[AgentTask, str] = {
    AgentTask.PARSE_JD: "gpt-4o-mini",
    AgentTask.GENERATE_RUBRIC: "gpt-4o",
    AgentTask.PARSE_RESUME: "gpt-4o-mini",
    AgentTask.MAP_EVIDENCE: "gpt-4o-mini",
    AgentTask.ASSESS_FIT: "gpt-4o-mini",
    AgentTask.ANALYZE_GAPS: "gpt-4o-mini",
    AgentTask.COACH_RESUME: "gpt-4o",
    AgentTask.VERIFY: "gpt-4o",
    AgentTask.WRITE_REPORT: "gpt-4o-mini",
}


class ModelRouter:
    """Selects model identifiers for agent tasks."""

    def __init__(self, overrides: dict[AgentTask, str] | None = None) -> None:
        self._map = {**DEFAULT_MODEL_MAP, **(overrides or {})}

    def select(self, task: AgentTask) -> str:
        """Return the model identifier for a given agent task."""
        return self._map[task]
