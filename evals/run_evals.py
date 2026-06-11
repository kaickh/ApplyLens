"""Run golden-case evaluations against the mock workflow."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import TypedDict

from app.workflow.graph import run_workflow
from app.workflow.state import build_deps
from evals import metrics
from evals.fixtures.sample_inputs import SAMPLE_JD, SAMPLE_RESUME

DATASET_PATH = Path(__file__).parent / "datasets" / "golden_cases.json"
OUTPUT_PATH = Path(__file__).parent / "last_run.json"


class MetricResult(TypedDict):
    """Raw metric results from a workflow run."""

    trace_id: str
    structured_validity: float
    evidence_precision: float
    evidence_recall: float
    hallucination_rate: float
    completion: bool
    fit_score: float
    span_count: int
    total_cost_usd: float


class CaseResult(MetricResult):
    """Evaluation case result with pass/fail metadata."""

    case_id: str
    passed: bool


async def _run_case(job_description: str, resume: str) -> MetricResult:
    """Run a single evaluation case and return metric results."""
    deps = build_deps()
    report, trace = await run_workflow(job_description, resume, deps)
    return {
        "trace_id": report.trace_id,
        "structured_validity": metrics.structured_validity(report),
        "evidence_precision": metrics.evidence_precision(report),
        "evidence_recall": metrics.evidence_recall(report),
        "hallucination_rate": metrics.hallucination_rate(report),
        "completion": metrics.completion(report),
        "fit_score": report.fit_score.overall,
        "span_count": len(trace.spans),
        "total_cost_usd": trace.total_cost_usd(),
    }


def main() -> int:
    """Execute evaluations and write summary results."""
    cases = json.loads(DATASET_PATH.read_text())
    for case in cases:
        case["job_description"] = SAMPLE_JD
        case["resume"] = SAMPLE_RESUME

    results: list[CaseResult] = []
    for case in cases:
        base = asyncio.run(_run_case(case["job_description"], case["resume"]))
        expectations = case["expectations"]
        passed = (
            base["structured_validity"] >= 0.8
            and base["completion"] is True
            and base["fit_score"] >= 0
        )
        if expectations.get("min_criteria"):
            passed = passed and base["structured_validity"] >= 0.8
        result: CaseResult = {
            **base,
            "case_id": case["id"],
            "passed": passed,
        }
        results.append(result)

        print(
            f"{case['id']}: validity={result['structured_validity']:.2f} "
            f"precision={result['evidence_precision']:.2f} "
            f"recall={result['evidence_recall']:.2f} "
            f"hallucination={result['hallucination_rate']:.2f} "
            f"fit={result['fit_score']} "
            f"passed={result['passed']}"
        )

    summary = {
        "total": len(results),
        "passed": sum(1 for r in results if r["passed"]),
        "results": results,
    }
    OUTPUT_PATH.write_text(json.dumps(summary, indent=2))
    print(f"\nSummary: {summary['passed']}/{summary['total']} passed")
    return 0 if summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
