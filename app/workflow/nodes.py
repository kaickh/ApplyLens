"""LangGraph workflow node implementations."""

from __future__ import annotations

from app.core.constants import DISCLAIMER
from app.core.tracing import TraceContext
from app.guardrails.input_guardrails import check_inputs
from app.guardrails.output_guardrails import check_report, enforce_disclaimer
from app.models.schemas import (
    CandidateReport,
    EvidenceMapperInput,
    FitAssessorInput,
    GapAnalyzerInput,
    ReportWriterInput,
    ResumeCoachInput,
    VerifierInput,
)
from app.scoring.fit_score import compute_fit_score
from app.workflow.state import WorkflowDeps, WorkflowState


async def input_guardrails_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Validate raw workflow inputs."""
    _ = deps
    trace: TraceContext = state["trace"]
    with trace.span("input_guardrails", kind="node"):
        report = check_inputs(state["job_description"], state["resume"])
    return {"input_guardrail": report}


async def parse_job_description_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Parse the job description into structured form."""
    trace = state["trace"]
    with trace.span("parse_job_description", kind="node"):
        parsed = await deps.jd_parser.run(state["job_description"], trace)
    return {"parsed_jd": parsed}


async def generate_rubric_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Generate a screening rubric from the parsed job description."""
    trace = state["trace"]
    with trace.span("generate_rubric", kind="node"):
        rubric = await deps.rubric_generator.run(state["parsed_jd"], trace)
    return {"rubric": rubric}


async def parse_resume_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Parse the resume into structured form."""
    trace = state["trace"]
    with trace.span("parse_resume", kind="node"):
        parsed = await deps.resume_parser.run(state["resume"], trace)
    return {"parsed_resume": parsed}


async def map_evidence_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Map resume evidence to rubric criteria."""
    trace = state["trace"]
    with trace.span("map_evidence", kind="node"):
        evidence = await deps.evidence_mapper.run(
            EvidenceMapperInput(rubric=state["rubric"], resume=state["parsed_resume"]),
            trace,
        )
    return {"evidence": evidence}


async def assess_fit_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Assess criterion-level fit using mapped evidence."""
    trace = state["trace"]
    with trace.span("assess_fit", kind="node"):
        assessments = await deps.fit_assessor.run(
            FitAssessorInput(rubric=state["rubric"], evidence=state["evidence"]),
            trace,
        )
    return {"assessments": assessments}


async def calculate_score_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Compute deterministic fit score from assessments."""
    _ = deps
    trace = state["trace"]
    with trace.span("calculate_score", kind="node"):
        fit_score = compute_fit_score(state["rubric"], state["assessments"])
    return {"fit_score": fit_score}


async def analyze_gaps_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Identify resume gaps relative to the rubric."""
    trace = state["trace"]
    with trace.span("analyze_gaps", kind="node"):
        gaps = await deps.gap_analyzer.run(
            GapAnalyzerInput(
                rubric=state["rubric"],
                assessments=state["assessments"],
                fit_score=state["fit_score"],
            ),
            trace,
        )
    return {"gaps": gaps}


async def suggest_improvements_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Generate resume improvement suggestions."""
    trace = state["trace"]
    with trace.span("suggest_improvements", kind="node"):
        suggestions = await deps.resume_coach.run(
            ResumeCoachInput(
                gaps=state["gaps"],
                resume=state["parsed_resume"],
                evidence=state["evidence"],
            ),
            trace,
        )
    return {"suggestions": suggestions}


async def verify_suggestions_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Verify coaching suggestions for unsupported claims."""
    trace = state["trace"]
    with trace.span("verify_suggestions", kind="node"):
        verification = await deps.verifier.run(
            VerifierInput(suggestions=state["suggestions"], resume=state["parsed_resume"]),
            trace,
        )
    return {"verification": verification}


async def output_guardrails_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Apply output guardrails to the assembled report draft."""
    _ = deps
    trace = state["trace"]
    with trace.span("output_guardrails", kind="node"):
        draft = CandidateReport(
            title=state["parsed_jd"].title,
            fit_score=state["fit_score"],
            rubric=state["rubric"],
            evidence=state["evidence"],
            assessments=state["assessments"],
            gaps=state["gaps"],
            suggestions=state["suggestions"],
            verification=state["verification"],
            narrative="",
            disclaimer=DISCLAIMER,
            trace_id=state["trace"].trace_id,
        )
        enforced = enforce_disclaimer(draft)
        report = check_report(enforced)
    return {"output_guardrail": report, "report": enforced}


async def build_report_node(state: WorkflowState, deps: WorkflowDeps) -> dict[str, object]:
    """Generate narrative and finalize the candidate report."""
    trace = state["trace"]
    with trace.span("build_report", kind="node"):
        narrative = await deps.report_writer.run(
            ReportWriterInput(
                title=state["parsed_jd"].title,
                fit_score=state["fit_score"],
                rubric=state["rubric"],
                evidence=state["evidence"],
                assessments=state["assessments"],
                gaps=state["gaps"],
                suggestions=state["suggestions"],
                verification=state["verification"],
            ),
            trace,
        )
        report = state["report"].model_copy(update={"narrative": narrative.narrative})
        report = enforce_disclaimer(report)
    return {"report": report}
