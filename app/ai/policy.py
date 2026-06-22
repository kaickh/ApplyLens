"""Task-to-tier routing policy for agent workloads."""

from app.ai.tiers import ModelTier
from app.models.enums import AgentTask

DEFAULT_TASK_TIERS: dict[AgentTask, ModelTier] = {
    AgentTask.PARSE_JD: ModelTier.WEAK,
    AgentTask.PARSE_RESUME: ModelTier.WEAK,
    AgentTask.MAP_EVIDENCE: ModelTier.WEAK,
    AgentTask.WRITE_REPORT: ModelTier.WEAK,
    AgentTask.GENERATE_RUBRIC: ModelTier.POWERFUL,
    AgentTask.ASSESS_FIT: ModelTier.POWERFUL,
    AgentTask.ANALYZE_GAPS: ModelTier.POWERFUL,
    AgentTask.COACH_RESUME: ModelTier.POWERFUL,
    AgentTask.VERIFY: ModelTier.THINKING,
}


class TaskTierPolicy:
    """Selects model tiers for agent tasks."""

    def __init__(self, overrides: dict[AgentTask, ModelTier] | None = None) -> None:
        self._map = {**DEFAULT_TASK_TIERS, **(overrides or {})}

    def select(self, task: AgentTask) -> ModelTier:
        """Return the model tier for a given agent task."""
        return self._map[task]
