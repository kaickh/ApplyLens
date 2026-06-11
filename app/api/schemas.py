"""API request and response schemas."""

from pydantic import BaseModel, ConfigDict, Field

from app.models.schemas import CandidateReport


class AnalyzeRequest(BaseModel):
    """Request body for screening analysis."""

    model_config = ConfigDict(extra="forbid")

    job_description: str = Field(min_length=1)
    resume: str = Field(min_length=1)


class AnalyzeResponse(CandidateReport):
    """Response containing the full candidate report."""
