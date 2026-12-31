# Implementation Plan: Feature 001 — Repository and Development Foundation

**Feature ID:** 001  
**Branch:** `main` (suggested feature branch: `001-repository-foundation`)  
**Status:** Approved by project owner (2026-12-31)  
**Detailed execution plan:** [docs/feature-001-implementation-plan.md](../../docs/feature-001-implementation-plan.md)

## Technical Decisions

| Area | Decision |
|---|---|
| Repository model | Single Git monorepo, modular monolith |
| Frontend | Next.js **14.2.x** App Router + TypeScript |
| Node.js | 20 LTS (pinned via `.nvmrc`) |
| Frontend package manager | `pnpm` (pinned via `packageManager` in `frontend/package.json`) |
| Backend | Python 3.11+ + FastAPI + Uvicorn |
| Python tooling | `uv` with locked `uv.lock`, Ruff (lint/format), `mypy` (type checking), `pytest` |
| Health endpoints | Frontend: `GET /api/health`; Backend: `GET /health` (liveness) and `GET /ready` (process readiness only) |
| Containers | Independent multi-stage `frontend/Dockerfile` and `backend/Dockerfile`, non-root runtime, bind `0.0.0.0` |
| Local orchestration | Root `docker-compose.yml` running frontend + backend; Supabase not required |
| CI | GitHub Actions on PR and push to `main`: frontend checks, backend checks, Docker image builds, secret scanning (gitleaks); least-privilege permissions; no registry push or deploy |
| Hosting target | Bunny Magic Containers (assumptions documented; no resources provisioned) |
| Default branch | `main` |

## Architecture Boundaries

- `frontend/`: UI, App Router pages, non-sensitive `/api/health` route, standalone Next.js build. No privileged keys or server-only secrets in `NEXT_PUBLIC_*`.
- `backend/`: FastAPI application (`app.main:app`), `/health` and `/ready`, pytest suite, Ruff + mypy config. No Supabase/Auth/AI integrations in Feature 001.
- `infrastructure/`: Container/local orchestration notes and conventions (no Terraform/Kubernetes/cloud provisioning).
- `docs/`: Architecture overview, development workflow, operations / Bunny Magic Containers readiness checklist, and ADRs placeholder policy.
- `.specify/` and `specs/001-repository-foundation/`: Agent-neutral, authoritative Spec Kit artifacts.

## Phases

1. Phase 0 — Preflight and Spec Kit consolidation (`T-001`–`T-004`)
2. Phase 1 — Repository hygiene and conventions (`T-011`–`T-016`)
3. Phase 2 — Frontend scaffold (`T-021`–`T-027`)
4. Phase 3 — Backend scaffold (`T-031`–`T-037`)
5. Phase 4 — Independent Docker images (`T-041`–`T-047`)
6. Phase 5 — Local orchestration (`T-051`–`T-055`)
7. Phase 6 — GitHub Actions CI (`T-061`–`T-067`)
8. Phase 7 — Documentation and Bunny readiness notes (`T-071`–`T-077`)
9. Phase 8 — Final verification and handoff (`T-081`–`T-087`)

## Acceptance Criteria Traceability

See `docs/feature-001-implementation-plan.md` §5 for AC-01 through AC-12 mapping.

## Scope Exclusions

No auth, workspaces, brands, Gemini/BYOK, Vault, storage, content generation, publishing, billing, admin, analytics, Supabase provisioning, or production deployment.
