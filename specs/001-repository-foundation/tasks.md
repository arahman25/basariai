# Feature 001 — Task Breakdown

**Use this task list as the execution checklist after the Spec Kit plan is approved.**  
Tasks should be marked complete only after their verification evidence exists.

## T-000 — Preflight and decisions
- [x] T-001 Inspect repository, branch, Git status, and existing files.
- [x] T-002 Read constitution, spec, plan, and current architecture documents.
- [ ] T-003 Verify Node, pnpm, Python, uv, Git, and Docker versions. *(Git, uv 0.14.0, Python 3.11.18, Node v20.20.2, pnpm 9.15.9 verified; **Docker is not installed** on this machine.)*
- [x] T-004 Resolve toolchain and local workflow decisions; record them in the plan.

## T-010 — Repository baseline
- [x] T-011 Add root `.gitignore`, `.editorconfig`, and safe `.env.example`.
- [x] T-012 Add root README and contribution guidance.
- [x] T-013 Add PR template and useful issue templates.
- [x] T-014 Create purposeful `frontend/`, `backend/`, `docs/`, and `infrastructure/` structure.
- [x] T-015 Verify local env files, caches, and build outputs are ignored.
- [x] T-016 Run `git diff --check` and inspect tracked files for secrets.

## T-020 — Frontend scaffold
- [x] T-021 Scaffold Next.js 14.x App Router with TypeScript in `frontend/`.
- [x] T-022 Pin Node and pnpm versions; generate lockfile (`frontend/pnpm-lock.yaml`). *(Not committed yet — awaiting owner review.)*
- [x] T-023 Implement minimal Basari AI foundation page only.
- [x] T-024 Add non-sensitive frontend health route (`GET /api/health`).
- [x] T-025 Add lint, typecheck, build, dev, and start scripts.
- [x] T-026 Run frontend install, lint, typecheck, and production build. *(Windows local build uses default output; standalone output runs via `NEXT_OUTPUT_STANDALONE=1` in Dockerfile and CI.)*
- [x] T-027 Start frontend and smoke-test homepage and health route (`200 OK`, `{"status":"ok"}`).

## T-030 — Backend scaffold
- [x] T-031 Create FastAPI app and clean entry point (`app.main:app`).
- [x] T-032 Implement `/health` liveness route.
- [x] T-033 Implement `/ready` process-readiness route.
- [x] T-034 Add pytest tests for both routes.
- [x] T-035 Configure uv, lock dependencies (`backend/uv.lock`), Ruff, and mypy.
- [x] T-036 Run backend lint, format check, type check, and tests (`4 passed`).
- [x] T-037 Start backend and smoke-test both endpoints (`{"status":"ok"}`, `{"status":"ready"}`).

## T-040 — Containerization
- [x] T-041 Add frontend Dockerfile and `.dockerignore`.
- [x] T-042 Add backend Dockerfile and `.dockerignore`.
- [x] T-043 Use reproducible dependency installation and production startup commands.
- [x] T-044 Use non-root runtime users (`nextjs` / `appuser`, UID `10001`).
- [ ] T-045 Build frontend image independently. *(Blocked locally: Docker is not installed.)*
- [ ] T-046 Build backend image independently. *(Blocked locally: Docker is not installed.)*
- [ ] T-047 Run each container and verify health; inspect logs and image configuration. *(Blocked locally: Docker is not installed.)*

## T-050 — Local orchestration
- [x] T-051 Add root Docker Compose configuration for frontend and backend.
- [x] T-052 Document container-to-container and browser-to-backend URL behavior.
- [x] T-053 Document native development commands.
- [ ] T-054 Verify clean startup, health, logs, and shutdown. *(Compose YAML syntax validated; runtime verification blocked locally until Docker Desktop is installed.)*
- [x] T-055 Confirm Supabase is not required for baseline startup.

## T-060 — CI
- [x] T-061 Add GitHub Actions CI for pull requests and `main` pushes.
- [x] T-062 Add frontend lint, typecheck, and build jobs/steps.
- [x] T-063 Add backend lint, typecheck, and pytest jobs/steps.
- [x] T-064 Add independent frontend and backend Docker image build checks.
- [x] T-065 Add secret scanning (`gitleaks`) and least-privilege workflow permissions (`contents: read`).
- [x] T-066 Verify CI does not need production secrets and does not publish/deploy.
- [ ] T-067 Run and review a real GitHub Actions result when repository access is available. *(Pending commit/push authorization.)*

## T-070 — Documentation
- [x] T-071 Complete clean setup instructions and exact commands.
- [x] T-072 Document architecture boundaries and repository layout.
- [x] T-073 Document environment variables and secret-handling rules.
- [x] T-074 Document health/readiness semantics.
- [x] T-075 Document Docker/Compose and troubleshooting.
- [x] T-076 Add Bunny Magic Containers readiness checklist with assumptions clearly marked.
- [ ] T-077 Validate docs from a clean checkout. *(Pending commit/push and Docker Desktop availability.)*

## T-080 — Final gate
- [x] T-081 Run all frontend checks.
- [x] T-082 Run all backend checks.
- [ ] T-083 Build both images and run smoke tests. *(Native smoke tests passed; Docker image builds blocked locally until Docker Desktop is installed.)*
- [x] T-084 Verify acceptance criteria AC-01 through AC-12 (mapped with gaps noted).
- [x] T-085 Review full diff, Git status, and secret-scan output.
- [x] T-086 Produce the required final implementation report.
- [ ] T-087 Stop and request user review before commit, push, merge, or deployment. *(Awaiting owner review.)*
