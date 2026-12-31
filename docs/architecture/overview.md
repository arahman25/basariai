# Basari AI Architecture Overview (Feature 001)

## Architectural model
Basari AI is a **single-repository modular monolith** with two independently built and deployed containers:

- **`frontend/`** — Next.js 14.x App Router + TypeScript. Serves the web UI and a minimal, non-sensitive container health route (`GET /api/health`).
- **`backend/`** — Python 3.11+ + FastAPI + Uvicorn. Serves the API and exposes liveness (`GET /health`) and process-readiness (`GET /ready`) routes.

## Component boundaries

| Area | Responsibility in Feature 001 | Deferred to later features |
|---|---|---|
| `frontend/` | Minimal foundation status page, `GET /api/health`, lint/typecheck/build setup | Auth UI, dashboard, i18n/RTL, brand/workspace UI |
| `backend/` | FastAPI app factory, env-based settings, `/health`, `/ready`, pytest/Ruff/mypy | Supabase JWT verification, `/api/v1` domain modules, AI adapters |
| Supabase | **Not integrated yet** | Auth, PostgreSQL, RLS tenant isolation, Vault, Object Storage |
| Bunny Magic Containers | Target hosting documented only | Image registry push, container provisioning, live health-check validation |
| `.specify/` & `specs/` | Agent-neutral, authoritative specifications and plans | Future feature specs (`002-*`, etc.) |

## Runtime URL semantics (frontend ↔ backend)
Two distinct URLs exist depending on where code executes:

- **`INTERNAL_API_BASE_URL` (server-side only):** Used by Next.js server code or containers inside Docker Compose (e.g., `http://backend:8000`). Never exposed to the browser.
- **`NEXT_PUBLIC_API_BASE_URL` (browser-safe public URL):** Used by browser code (e.g., `http://localhost:8000` locally, or the public HTTPS API domain in deployed environments). Must never contain secrets or internal service names.

## Health & readiness semantics
- **Frontend `GET /api/health`:** Returns `200 OK` with `{"status":"ok"}`. Does not read or expose environment variables, headers, or backend diagnostics.
- **Backend `GET /health`:** Liveness probe. Returns `200 OK` with `{"status":"ok"}` whenever the FastAPI process can serve HTTP requests.
- **Backend `GET /ready`:** Process-only readiness probe in Feature 001. Returns `200 OK` with `{"status":"ready"}`. External dependency checks (PostgreSQL/Supabase) will be added in later features when those integrations are approved.

## Stateless container guarantee
Neither container stores durable application data on local disk. Future durable state belongs in managed Supabase PostgreSQL and Object Storage.
