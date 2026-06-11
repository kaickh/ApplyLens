"""Base agent abstraction for structured LLM tasks."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from pydantic import BaseModel

from app.ai.model_router import ModelRouter
from app.ai.provider import LLMProvider
from app.ai.schemas import PromptSpec
from app.core.tracing import TraceContext
from app.models.enums import AgentTask


class BaseAgent[TIn, TOut: BaseModel](ABC):
    """Reusable agent that routes models and calls the LLM provider."""

    task: ClassVar[AgentTask]
    output_schema: ClassVar[type[BaseModel]]

    def __init__(self, provider: LLMProvider, router: ModelRouter) -> None:
        self._provider = provider
        self._router = router

    @abstractmethod
    def build_prompt(self, data: TIn) -> PromptSpec:
        """Build the prompt for this agent's task."""

    async def run(self, data: TIn, trace: TraceContext) -> TOut:
        """Execute the agent and return a structured output."""
        model = self._router.select(self.task)
        prompt = self.build_prompt(data)
        with trace.span(name=self.__class__.__name__, kind="agent", model=model):
            result = await self._provider.complete_structured(
                prompt=prompt,
                schema=self.output_schema,
                model=model,
                trace=trace,
            )
        return result  # type: ignore[return-value]
