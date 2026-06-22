# ApplyLens — Agent Guidance

ApplyLens is an AI-native, multi-agent job application transparency and resume evaluation platform.

## Project Map

```
app/
  core/         Settings, tracing, constants
  models/       Pydantic schemas and enums
  ai/           LLM provider abstraction, tier config, LLMManager, prompts
  agents/       9 specialized agents
  workflow/     LangGraph state machine (state, nodes, graph)
  tools/        Deterministic scoring/validation helpers
  guardrails/   Input/output/privacy guardrails
  scoring/      Deterministic fit score computation
  services/     AnalysisService orchestration
  persistence/  RunRepository (memory in M1)
  api/          FastAPI routes
  templates/    Jinja2 + HTMX UI
evals/          Evaluation framework
tests/          pytest suite
```

## Agents and I/O Schemas

| Agent | Input | Output |
|-------|-------|--------|
| JobDescriptionParserAgent | `str` | `ParsedJobDescription` |
| RubricGeneratorAgent | `ParsedJobDescription` | `ScreeningRubric` |
| ResumeParserAgent | `str` | `ParsedResume` |
| EvidenceMapperAgent | `EvidenceMapperInput` | `EvidenceMap` |
| FitAssessorAgent | `FitAssessorInput` | `FitAssessment` |
| GapAnalyzerAgent | `GapAnalyzerInput` | `GapAnalysis` |
| ResumeCoachAgent | `ResumeCoachInput` | `ResumeImprovementSuggestions` |
| VerifierAgent | `VerifierInput` | `VerificationResult` |
| ReportWriterAgent | `ReportWriterInput` | `ReportNarrative` |

## Run Commands

```bash
uv sync
uv run uvicorn app.main:app --reload
uv run pytest
uv run ruff check .
uv run mypy .
uv run python -m evals.run_evals
```

## Layering Rules

- Prompts only in `app/ai/prompts/`
- Provider SDKs only in `app/ai/*_provider.py`
- Nodes orchestrate only; no prompts, no provider calls, no scoring math
- LLMs never produce final numeric scores
- All cross-boundary data is Pydantic v2
- Agents request a **model tier** (`WEAK`, `POWERFUL`, `THINKING`) via `TaskTierPolicy`; they never select a provider or model directly
- `LLMManager` resolves tiers using `models.toml` and dispatches to provider adapters (`OpenAIProvider`, `AnthropicProvider`, `MockProvider`)
- `TaskTierPolicy` maps `AgentTask -> ModelTier` (code defaults, overridable)
- Tier bindings live in repo-root `models.toml`; optional env overrides via `APPLYLENS_TIER_<TIER>_PROVIDER` / `APPLYLENS_TIER_<TIER>_MODEL`

## Responsible AI

Use careful language. Never claim to know why a candidate was rejected. Every report includes the mandatory simulated-analysis disclaimer. Never log raw resume or job description content.
