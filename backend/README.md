# Basari AI Backend

Python + FastAPI foundation service for Basari AI (Feature 001).

## Endpoints
- `GET /health` — liveness probe; returns `{"status": "ok"}`.
- `GET /ready` — process-only readiness probe in Feature 001; returns `{"status": "ready"}`.
- `GET /docs` — interactive OpenAPI documentation (enabled in development).

No authentication, Supabase, database, or AI provider integrations are implemented in Feature 001. Future product endpoints will be versioned under `/api/v1`.

## Local development (with `uv`)
```bash
uv sync --locked
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Checks
```bash
uv run ruff format --check .
uv run ruff check .
uv run mypy app
uv run pytest
```
