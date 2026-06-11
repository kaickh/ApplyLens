"""Tests for evaluation framework."""

from evals import metrics
from evals.run_evals import main
from tests.test_guardrails import _sample_report


def test_metrics_on_sample_report() -> None:
    """Metrics should return sane values for a valid report."""
    report = _sample_report()
    assert metrics.structured_validity(report) >= 0.8
    assert metrics.completion(report) is True
    assert 0.0 <= metrics.hallucination_rate(report) <= 1.0


def test_run_evals_main() -> None:
    """run_evals.main should exit 0 when all cases pass."""
    assert main() == 0
