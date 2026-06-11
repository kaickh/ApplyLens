"""Pydantic domain schemas for workflow artifacts."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import FitLevel, Seniority, VerificationStatus


class StrictModel(BaseModel):
    """Base model forbidding unknown fields."""

    model_config = ConfigDict(extra="forbid")


class ParsedJobDescription(StrictModel):
    """Structured representation of a parsed job description."""

    title: str = Field(description="Job title")
    requirements: list[str] = Field(description="Required qualifications")
    responsibilities: list[str] = Field(description="Role responsibilities")
    skills: list[str] = Field(description="Required or preferred skills")
    seniority: Seniority = Field(description="Inferred seniority level")
    domain: str = Field(description="Industry or domain context")
    notes: str = Field(default="", description="Additional parsing notes")


class RubricCriterion(StrictModel):
    """A single weighted screening criterion."""

    criterion_id: str = Field(description="Stable slug identifier")
    name: str = Field(description="Criterion display name")
    description: str = Field(description="What recruiters evaluate")
    weight: float = Field(ge=0.0, le=1.0, description="Relative importance weight")
    rationale: str = Field(description="Why this criterion matters")


class ScreeningRubric(StrictModel):
    """Recruiter-style screening rubric derived from a job description."""

    criteria: list[RubricCriterion] = Field(description="Weighted screening criteria")
    summary: str = Field(description="Rubric overview")

    @field_validator("criteria")
    @classmethod
    def normalize_weights(cls, criteria: list[RubricCriterion]) -> list[RubricCriterion]:
        """Normalize criterion weights to sum to approximately 1.0."""
        if not criteria:
            return criteria
        total = sum(c.weight for c in criteria)
        if total <= 0:
            equal = 1.0 / len(criteria)
            return [c.model_copy(update={"weight": equal}) for c in criteria]
        if abs(total - 1.0) < 0.01:
            return criteria
        return [c.model_copy(update={"weight": c.weight / total}) for c in criteria]


class ResumeExperience(StrictModel):
    """A single work experience entry from a resume."""

    company: str
    role: str
    start: str
    end: str
    bullets: list[str]


class ParsedResume(StrictModel):
    """Structured representation of a parsed resume."""

    name: str = ""
    summary: str = ""
    experience: list[ResumeExperience] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)


class EvidenceItem(StrictModel):
    """Resume evidence mapped to a rubric criterion."""

    criterion_id: str
    quote: str = Field(description="Verbatim resume snippet")
    source: str = Field(description="Location in resume structure")
    relevance: float = Field(ge=0.0, le=1.0)


class EvidenceMap(StrictModel):
    """Mapping of resume evidence to rubric criteria."""

    mapped: list[EvidenceItem] = Field(default_factory=list)
    missing_criteria: list[str] = Field(default_factory=list)


class CriterionAssessment(StrictModel):
    """Assessment of fit for a single rubric criterion."""

    criterion_id: str
    fit: FitLevel
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    evidence_refs: list[str] = Field(default_factory=list)


class FitAssessment(StrictModel):
    """Collection of per-criterion fit assessments."""

    assessments: list[CriterionAssessment] = Field(default_factory=list)


class FitScore(StrictModel):
    """Deterministic numeric fit score derived from assessments."""

    overall: float = Field(ge=0.0, le=100.0)
    band: Literal["strong", "moderate", "weak"]
    per_criterion: dict[str, float] = Field(default_factory=dict)
    method: str = "weighted_deterministic_v1"


class Gap(StrictModel):
    """Identified weakness or missing evidence for a criterion."""

    criterion_id: str
    severity: Literal["high", "medium", "low"]
    description: str
    impact: str


class GapAnalysis(StrictModel):
    """Summary of resume gaps relative to the rubric."""

    gaps: list[Gap] = Field(default_factory=list)
    summary: str


class ImprovementSuggestion(StrictModel):
    """A grounded resume improvement recommendation."""

    target: str
    original: str
    suggestion: str
    grounded_in: list[str] = Field(default_factory=list)
    introduces_new_claim: bool = False


class ResumeImprovementSuggestions(StrictModel):
    """Collection of resume coaching suggestions."""

    suggestions: list[ImprovementSuggestion] = Field(default_factory=list)


class VerificationFlag(StrictModel):
    """Verification outcome for a single suggestion."""

    suggestion_index: int
    status: VerificationStatus
    reason: str


class VerificationResult(StrictModel):
    """Aggregated verification outcome for coaching suggestions."""

    flags: list[VerificationFlag] = Field(default_factory=list)
    overall: VerificationStatus
    requires_human_review: bool


class ReportNarrative(StrictModel):
    """Narrative summary produced by the report writer agent."""

    narrative: str


class CandidateReport(StrictModel):
    """Final candidate-facing screening analysis report."""

    title: str
    fit_score: FitScore
    rubric: ScreeningRubric
    evidence: EvidenceMap
    assessments: FitAssessment
    gaps: GapAnalysis
    suggestions: ResumeImprovementSuggestions
    verification: VerificationResult
    narrative: str
    disclaimer: str
    trace_id: str


class EvidenceMapperInput(StrictModel):
    """Input bundle for the evidence mapper agent."""

    rubric: ScreeningRubric
    resume: ParsedResume


class FitAssessorInput(StrictModel):
    """Input bundle for the fit assessor agent."""

    rubric: ScreeningRubric
    evidence: EvidenceMap


class GapAnalyzerInput(StrictModel):
    """Input bundle for the gap analyzer agent."""

    rubric: ScreeningRubric
    assessments: FitAssessment
    fit_score: FitScore


class ResumeCoachInput(StrictModel):
    """Input bundle for the resume coach agent."""

    gaps: GapAnalysis
    resume: ParsedResume
    evidence: EvidenceMap


class VerifierInput(StrictModel):
    """Input bundle for the verifier agent."""

    suggestions: ResumeImprovementSuggestions
    resume: ParsedResume


class ReportWriterInput(StrictModel):
    """Input bundle for the report writer agent."""

    title: str
    fit_score: FitScore
    rubric: ScreeningRubric
    evidence: EvidenceMap
    assessments: FitAssessment
    gaps: GapAnalysis
    suggestions: ResumeImprovementSuggestions
    verification: VerificationResult
