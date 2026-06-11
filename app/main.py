"""FastAPI application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import get_settings
from app.persistence.memory_repository import MemoryRunRepository
from app.services.analysis_service import AnalysisService
from app.workflow.state import build_deps


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize application services on startup."""
    settings = get_settings()
    deps = build_deps(settings)
    repository = MemoryRunRepository()
    app.state.analysis_service = AnalysisService(deps, repository)
    yield


app = FastAPI(title="ApplyLens", version="0.1.0", lifespan=lifespan)
app.include_router(router)

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
