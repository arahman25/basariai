# Basari AI

Modular-monolith monorepo for **Basari AI**, with independently containerized **Next.js 14.x** frontend and **Python + FastAPI** backend applications.

> **Current status:** Text-first Instagram MVP vertical slice implemented (Auth & Profile, BYOK Gemini Vault integration, Brand Kits, Instagram Studio with English / Modern Standard Arabic / Egyptian Arabic RTL, Generation History, Super Admin Analytics, Supabase SQL/RLS migration, and production launch runbook). See [Production Go-Live Runbook](docs/operations/launch-checklist.md) to deploy on `basarai.app`.

## Repository layout

```text
basari-ai/
├── .github/
│   ├── workflows/ci.yml           # PR & main CI gates (lint, type, test, build, docker, secret scan)
│   ├── ISSUE_TEMPLATE/            # Bug and feature request templates
│   └── pull_request_template.md
├── .specify/                      # Agent-neutral Spec Kit constitution, scripts, templates
├── specs/
│   └── 001-repository-foundation/ # Approved Feature 001 spec, plan, tasks
├── frontend/                      # Next.js 14.x App Router + TypeScript (port 3000)
├── backend/                       # Python 3.11+ + FastAPI + uv (port 8000)
├── infrastructure/
│   ├── docker/                    # Independent image build conventions
│   └── local/                     # Local orchestration conventions
├── docs/
│   ├── architecture/              # Overview and ADRs
│   ├── development/               # Local setup and workflows
│   └── operations/                # Bunny Magic Containers readiness and troubleshooting
├── .editorconfig
├── .env.example                   # Safe placeholder env vars (no secrets)
├── .gitignore
├── .nvmrc                         # Node.js 20 LTS pin
├── CONTRIBUTING.md
└── docker-compose.yml             # Local frontend + backend orchestration
```

## Prerequisites
- **Git**
- **Node.js 20 LTS** (`.nvmrc`) and **pnpm 9.x** (`corepack enable`)
- **Python 3.11+** and **uv**
- **Docker Desktop** (for container builds and Docker Compose)

## Quick start

### 1. Configure environment files (optional — safe defaults work out of the box)
```powershell
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env.local
Copy-Item backend\.env.example backend\.env
```

### 2. Run with Docker Compose
```bash
docker compose up --build
```
- Frontend: http://localhost:3000 (health: `/api/health`)
- Backend: http://localhost:8000 (liveness: `/health`, readiness: `/ready`, docs: `/docs`)

Stop cleanly:
```bash
docker compose down
```

### 3. Run natively (without Docker)
**Backend:**
```bash
cd backend
uv sync --locked
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend (second terminal):**
```bash
cd frontend
pnpm install --frozen-lockfile
pnpm dev
```

## Verification commands

### Frontend
```bash
cd frontend
pnpm install --frozen-lockfile
pnpm lint
pnpm typecheck
pnpm build
```

### Backend
```bash
cd backend
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run mypy app
uv run pytest
```

### Containers
```bash
docker build -t basari-ai-frontend:local ./frontend
docker build -t basari-ai-backend:local ./backend
docker compose config
```

## Documentation
- [Architecture Overview](docs/architecture/overview.md)
- [Local Development Guide](docs/development/local-setup.md)
- [Production Go-Live Runbook (`basarai.app`)](docs/operations/launch-checklist.md)
- [Bunny Magic Containers Readiness Checklist](docs/operations/bunny-magic-containers.md)
- [Troubleshooting](docs/operations/troubleshooting.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Spec Kit Constitution](.specify/memory/constitution.md)
- [Feature 001 Specification](specs/001-repository-foundation/spec.md)
- [Feature 001 Plan](specs/001-repository-foundation/plan.md)
- [Feature 001 Tasks](specs/001-repository-foundation/tasks.md)

## Security & scope notice
- Never commit `.env` files, API keys, service-role keys, or real customer data.
- Never place server-only secrets in `NEXT_PUBLIC_*`.
- Spec Kit artifacts under `.specify/` and `specs/` are the single agent-neutral source of truth.
- Deployment to Bunny Magic Containers and Supabase integration are intentionally out of scope for Feature 001.
