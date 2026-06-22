"""Shared pytest fixtures."""

import pytest

from app.ai.factory import build_manager
from app.ai.policy import TaskTierPolicy
from app.core.config import Settings
from app.persistence.memory_repository import MemoryRunRepository
from app.services.analysis_service import AnalysisService
from app.workflow.state import WorkflowDeps, build_deps


@pytest.fixture
def settings() -> Settings:
    """Return test settings using the mock provider."""
    return Settings(llm_provider="mock")


@pytest.fixture
def manager(settings: Settings):
    """Return a mock-configured LLM manager."""
    return build_manager(settings)


@pytest.fixture
def policy() -> TaskTierPolicy:
    """Return the default task tier policy."""
    return TaskTierPolicy()


@pytest.fixture
def deps(settings: Settings) -> WorkflowDeps:
    """Return workflow dependencies configured for tests."""
    return build_deps(settings)


@pytest.fixture
def repository() -> MemoryRunRepository:
    """Return an in-memory run repository."""
    return MemoryRunRepository()


@pytest.fixture
def service(deps: WorkflowDeps, repository: MemoryRunRepository) -> AnalysisService:
    """Return a configured analysis service."""
    return AnalysisService(deps, repository)
