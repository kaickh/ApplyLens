"""Input validation guardrails."""

from app.guardrails.policy import GuardrailReport, GuardrailViolation

MAX_INPUT_LENGTH = 50_000
INJECTION_MARKERS = ("ignore previous", "system:", "<script", "jailbreak")


def check_inputs(job_description: str, resume: str) -> GuardrailReport:
    """Validate job description and resume inputs."""
    violations: list[GuardrailViolation] = []

    if not job_description.strip():
        violations.append(GuardrailViolation(kind="empty_input", detail="Job description is empty"))
    if not resume.strip():
        violations.append(GuardrailViolation(kind="empty_input", detail="Resume is empty"))
    if len(job_description) > MAX_INPUT_LENGTH:
        violations.append(
            GuardrailViolation(kind="length_exceeded", detail="Job description exceeds max length")
        )
    if len(resume) > MAX_INPUT_LENGTH:
        violations.append(
            GuardrailViolation(kind="length_exceeded", detail="Resume exceeds max length")
        )

    combined = f"{job_description}\n{resume}".lower()
    for marker in INJECTION_MARKERS:
        if marker in combined:
            violations.append(
                GuardrailViolation(kind="injection_marker", detail=f"Detected marker: {marker}")
            )

    return GuardrailReport(passed=len(violations) == 0, violations=violations)
