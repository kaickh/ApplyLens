# ApplyLens

AI-native, multi-agent job application transparency and resume evaluation platform.

ApplyLens simulates a likely recruiter-style screening process derived from a job description and compares a candidate's resume against that rubric. It does **not** claim to know why a candidate was rejected.

## Quick Start

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 and submit a job description and resume.

## Development

```bash
uv run pytest
uv run ruff check .
uv run mypy .
uv run python -m evals.run_evals
```

## Architecture

- **LangGraph** orchestrates a multi-agent workflow
- **9 specialized agents** with structured Pydantic outputs
- **Mock provider** for M1 (no API keys required)
- **Deterministic scoring** separate from LLM reasoning
- **Guardrails** for responsible AI language and privacy

See [AGENTS.md](AGENTS.md) for detailed guidance.
