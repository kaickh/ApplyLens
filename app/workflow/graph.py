"""LangGraph workflow graph assembly and execution."""

from __future__ import annotations

from functools import partial
from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from app.core.tracing import TraceContext
from app.models.schemas import CandidateReport
from app.workflow import nodes
from app.workflow.state import WorkflowDeps, WorkflowState


def build_graph(
    deps: WorkflowDeps,
    checkpointer: MemorySaver | None = None,
) -> Any:
    """Build and compile the ApplyLens screening workflow graph."""
    graph = StateGraph(WorkflowState)

    graph.add_node("input_guardrails", partial(nodes.input_guardrails_node, deps=deps))
    graph.add_node("parse_job_description", partial(nodes.parse_job_description_node, deps=deps))
    graph.add_node("generate_rubric", partial(nodes.generate_rubric_node, deps=deps))
    graph.add_node("parse_resume", partial(nodes.parse_resume_node, deps=deps))
    graph.add_node("map_evidence", partial(nodes.map_evidence_node, deps=deps))
    graph.add_node("assess_fit", partial(nodes.assess_fit_node, deps=deps))
    graph.add_node("calculate_score", partial(nodes.calculate_score_node, deps=deps))
    graph.add_node("analyze_gaps", partial(nodes.analyze_gaps_node, deps=deps))
    graph.add_node("suggest_improvements", partial(nodes.suggest_improvements_node, deps=deps))
    graph.add_node("verify_suggestions", partial(nodes.verify_suggestions_node, deps=deps))
    graph.add_node("output_guardrails", partial(nodes.output_guardrails_node, deps=deps))
    graph.add_node("build_report", partial(nodes.build_report_node, deps=deps))

    graph.add_edge(START, "input_guardrails")
    graph.add_edge("input_guardrails", "parse_job_description")
    graph.add_edge("parse_job_description", "generate_rubric")
    graph.add_edge("generate_rubric", "parse_resume")
    graph.add_edge("parse_resume", "map_evidence")
    graph.add_edge("map_evidence", "assess_fit")
    graph.add_edge("assess_fit", "calculate_score")
    graph.add_edge("calculate_score", "analyze_gaps")
    graph.add_edge("analyze_gaps", "suggest_improvements")
    graph.add_edge("suggest_improvements", "verify_suggestions")
    # M3: conditional edges for HITL after verify_suggestions
    graph.add_edge("verify_suggestions", "output_guardrails")
    graph.add_edge("output_guardrails", "build_report")
    graph.add_edge("build_report", END)

    return graph.compile(checkpointer=checkpointer)


async def run_workflow(
    job_description: str,
    resume: str,
    deps: WorkflowDeps,
) -> tuple[CandidateReport, TraceContext]:
    """Execute the full screening workflow and return the report and trace."""
    trace = TraceContext()
    graph = build_graph(deps)
    initial: WorkflowState = {
        "job_description": job_description,
        "resume": resume,
        "trace": trace,
    }
    config = {"configurable": {"thread_id": trace.trace_id}}
    final_state = await graph.ainvoke(initial, config=config)
    report = final_state.get("report")
    workflow_trace = final_state.get("trace", trace)
    if report is None:
        raise RuntimeError("Workflow completed without producing a report")
    return report, workflow_trace
