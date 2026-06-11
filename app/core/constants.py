"""Application-wide constants including Responsible AI language policy."""

DISCLAIMER = (
    "This is a simulated screening analysis based only on the job description and "
    "resume you provided. It does not represent the employer's actual hiring criteria, "
    "ATS configuration, recruiter judgment, or hiring decision."
)

ALLOWED_PHRASES: list[str] = [
    "Likely screening rubric",
    "Based on the provided job description",
    "Your resume appears to demonstrate",
    "This criterion may be weaker because",
    "This recommendation requires confirmation",
    "This is a simulated analysis",
]

DISALLOWED_PHRASES: list[str] = [
    "This is why you were rejected",
    "This guarantees interviews",
    "This bypasses ATS",
    "Add fake experience",
    "Invent this achievement",
    "The recruiter rejected you because",
]
