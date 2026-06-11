"""Shared enumeration types for domain models."""

from enum import StrEnum


class Seniority(StrEnum):
    """Inferred seniority level from a job description."""

    INTERN = "intern"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    STAFF = "staff"
    PRINCIPAL = "principal"
    UNKNOWN = "unknown"


class FitLevel(StrEnum):
    """Qualitative fit level for a rubric criterion."""

    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    MISSING = "missing"


class VerificationStatus(StrEnum):
    """Verification outcome for a coaching suggestion."""

    PASS = "pass"
    NEEDS_CONFIRMATION = "needs_confirmation"
    FAIL = "fail"


class AgentTask(StrEnum):
    """Task identifiers used for model routing and agent binding."""

    PARSE_JD = "parse_jd"
    GENERATE_RUBRIC = "generate_rubric"
    PARSE_RESUME = "parse_resume"
    MAP_EVIDENCE = "map_evidence"
    ASSESS_FIT = "assess_fit"
    ANALYZE_GAPS = "analyze_gaps"
    COACH_RESUME = "coach_resume"
    VERIFY = "verify"
    WRITE_REPORT = "write_report"
