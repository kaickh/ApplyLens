"""Privacy-safe logging guardrails."""

from app.core.tracing import redact


def redact_for_logs(text: str) -> str:
    """Return a redacted representation safe for logs."""
    return redact(text)
