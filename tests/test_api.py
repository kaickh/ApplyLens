"""Tests for FastAPI routes."""

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.constants import DISCLAIMER
from app.main import app
from app.persistence.memory_repository import MemoryRunRepository
from app.services.analysis_service import AnalysisService
from app.workflow.state import build_deps
from evals.fixtures.sample_inputs import SAMPLE_JD, SAMPLE_RESUME


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    """Return an async HTTP client with initialized application state."""
    deps = build_deps()
    app.state.analysis_service = AnalysisService(deps, MemoryRunRepository())
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_healthz(client: AsyncClient) -> None:
    """Health check should return ok."""
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_index(client: AsyncClient) -> None:
    """Index page should render."""
    response = await client.get("/")
    assert response.status_code == 200
    assert "ApplyLens" in response.text


@pytest.mark.asyncio
async def test_analyze_form(client: AsyncClient) -> None:
    """POST /analyze should return a report with disclaimer and fit score."""
    response = await client.post(
        "/analyze",
        data={"job_description": SAMPLE_JD, "resume": SAMPLE_RESUME},
    )
    assert response.status_code == 200
    assert DISCLAIMER in response.text
    assert "Fit Score" in response.text


@pytest.mark.asyncio
async def test_analyze_json(client: AsyncClient) -> None:
    """POST /analyze/json should return JSON report."""
    response = await client.post(
        "/analyze/json",
        json={"job_description": SAMPLE_JD, "resume": SAMPLE_RESUME},
    )
    assert response.status_code == 200
    data = response.json()
    assert DISCLAIMER in data["disclaimer"]
    assert "fit_score" in data
