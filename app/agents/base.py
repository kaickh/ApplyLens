"""Base agent abstraction for structured LLM tasks."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from pydantic import BaseModel

from app.ai.manager import LLMManager
from app.ai.policy import TaskTierPolicy
from app.ai.provider import ProviderParseError
from app.ai.schemas import PromptSpec
from app.core.tracing import TraceContext, get_logger, redact
from app.models.enums import AgentTask

MAX_PARSE_RETRIES = 2
JSON_RETRY_REMINDER = "\n\nReturn ONLY valid JSON matching the schema."


class BaseAgent[TIn, TOut: BaseModel](ABC):
    """Reusable agent that routes tiers and calls the LLM manager."""

    task: ClassVar[AgentTask]
    output_schema: ClassVar[type[BaseModel]]

    def __init__(self, manager: LLMManager, policy: TaskTierPolicy) -> None:
        self._manager = manager
        self._policy = policy
        self._logger = get_logger(self.__class__.__name__)

    @abstractmethod
    def build_prompt(self, data: TIn) -> PromptSpec:
        """Build the prompt for this agent's task."""

    async def run(self, data: TIn, trace: TraceContext) -> TOut:
        """Execute the agent and return a structured output."""
        tier = self._policy.select(self.task)
        prompt = self.build_prompt(data)
        last_error: ProviderParseError | None = None

        for attempt in range(MAX_PARSE_RETRIES + 1):
            try:
                with trace.span(name=self.__class__.__name__, kind="agent"):
                    result = await self._manager.complete_structured(
                        tier=tier,
                        prompt=prompt,
                        schema=self.output_schema,
                        trace=trace,
                    )
                return result  # type: ignore[return-value]
            except ProviderParseError as exc:
                last_error = exc
                self._logger.warning(
                    "Parse error on attempt %d for %s (prompt %s): %s",
                    attempt + 1,
                    self.__class__.__name__,
                    redact(prompt.user),
                    exc,
                )
                if attempt < MAX_PARSE_RETRIES:
                    prompt = PromptSpec(
                        system=prompt.system,
                        user=prompt.user + JSON_RETRY_REMINDER,
                    )
                else:
                    raise

        if last_error is not None:
            raise last_error
        raise RuntimeError("Unreachable: agent run completed without result or error")
