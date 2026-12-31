# Local Development Guide

This guide covers running Basari AI locally with **Docker Compose** or **natively** (without Docker). Supabase is **not required** for Feature 001.

## Prerequisites
- Git
- Node.js **20 LTS** (see `.nvmrc`) and **pnpm** (version pinned in `frontend/package.json`)
- Python **3.11+** and **uv**
- Docker Desktop (for container builds and Docker Compose)

## 1. Environment files
Copy the placeholder environment files if you want custom local overrides (all defaults work out of the box for Feature 001):

```powershell
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env.local
Copy-Item backend\.env.example backend\.env
```

Real `.env*` files are ignored by Git. Never place secrets, service-role keys, or customer data in `.env.example` or `NEXT_PUBLIC_*`.

## 2. Option A — Run with Docker Compose
```bash
docker compose config
docker compose up --build
```
- Frontend: http://localhost:3000 (health: http://localhost:3000/api/health)
- Backend: http://localhost:8000 (liveness: http://localhost:8000/health, readiness: http://localhost:8000/ready, OpenAPI: http://localhost:8000/docs)

Stop cleanly:
```bash
docker compose down
```

## 3. Option B — Native development (without Docker)

### Backend
```bash
cd backend
uv sync --locked
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (in a second terminal)
```bash
cd frontend
pnpm install --frozen-lockfile
pnpm dev
```

## 4. Quality checks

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

### Independent container builds
```bash
docker build -t basari-ai-frontend:local ./frontend
docker build -t basari-ai-backend:local ./backend
```

### Git hygiene
```bash
git status --short
git diff --check
git diff --stat
```
