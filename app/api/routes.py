"""FastAPI HTTP routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from app.api.schemas import AnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _get_service(request: Request) -> AnalysisService:
    """Retrieve the analysis service from application state."""
    service: AnalysisService | None = getattr(request.app.state, "analysis_service", None)
    if service is None:
        raise HTTPException(status_code=500, detail="Analysis service not initialized")
    return service


@router.get("/", response_class=HTMLResponse)
async def index(request: Request) -> Any:
    """Render the analysis input form."""
    return templates.TemplateResponse(request, "index.html", {"request": request})


@router.post("/analyze")
async def analyze(
    request: Request,
    job_description: str = Form(default=""),
    resume: str = Form(default=""),
) -> Any:
    """Run screening analysis and return HTML or JSON."""
    service = _get_service(request)
    try:
        report = await service.analyze(job_description, resume)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if request.headers.get("accept", "").startswith("application/json"):
        return JSONResponse(content=report.model_dump())

    return templates.TemplateResponse(
        request,
        "report.html",
        {"request": request, "report": report},
    )


@router.post("/analyze/json", response_model=None)
async def analyze_json(request: Request, body: AnalyzeRequest) -> Any:
    """Run screening analysis and return JSON."""
    service = _get_service(request)
    try:
        report = await service.analyze(body.job_description, body.resume)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return report


@router.get("/trace/{trace_id}", response_class=HTMLResponse)
async def trace_view(request: Request, trace_id: str) -> Any:
    """Render workflow trace details for a run."""
    service = _get_service(request)
    trace = await service.get_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")
    return templates.TemplateResponse(
        request,
        "_trace.html",
        {"request": request, "trace": trace},
    )


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
