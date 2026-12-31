# Basari AI — Feature 001 Implementation Plan
## Repository and Development Foundation

**Project:** Basari AI  
**Repository:** `basari-ai` (private)  
**Feature:** `001-repository-foundation`  
**Target coding agent:** Google Antigravity + Gemini  
**Architecture:** Monorepo / modular monolith; frontend and backend independently containerized  
**Status:** Implementation plan for review and execution after Spec Kit artifacts are approved

---

## 0. Mission and execution contract

Build a clean, reproducible, secure development foundation for Basari AI. The output is a repository that a new developer can clone, configure, run locally, test, and build into two independent container images.

### Non-negotiable project decisions

- Frontend: **Next.js 14.x**, App Router, TypeScript.
- Backend: **Python + FastAPI**.
- Database/auth/storage/secrets platform for later features: **Supabase** (PostgreSQL, Auth, Storage, Vault).
- Hosting target: **Bunny Magic Containers**; do not assume undocumented platform features.
- Frontend and backend are separate deployable containers.
- One Git repository, modular monolith; do not create microservices.
- GitHub is the source of truth.
- Spec Kit artifacts are agent-neutral and authoritative.
- AI coding agents must not silently change architecture or scope.
- No production credentials, production resources, or real customer data in this feature.

### Explicitly out of scope

Do not implement:
- Signup, login, OAuth, password reset, sessions, or user profile flows.
- Workspace, member, role, brand, or agency features.
- Gemini integration, BYOK, provider credential management, or Vault secret retrieval.
- Caption, hashtag, image, carousel, or social publishing functionality.
- Billing, subscriptions, global admin, or analytics.
- Production Supabase provisioning or production deployment.
- Kubernetes, microservices, or unnecessary infrastructure.

### Execution rules for Antigravity

1. Read the repository constitution, Feature 001 spec, this plan, and task list before editing.
2. Inspect the current repository and Git status first. Do not overwrite existing work.
3. Work in small phases. After each phase, run its validation commands and report results.
4. Do not fabricate successful command output, test results, or deployment status.
5. If a command fails, diagnose and fix it; do not suppress or bypass the check.
6. If an architecture decision is needed, stop and present options with a recommendation.
7. Do not add dependencies or infrastructure without explaining why they are needed.
8. Do not commit, push, merge, create GitHub settings, or provision cloud resources unless the user explicitly authorizes that action.
9. Keep secrets out of source code, browser bundles, logs, screenshots, and generated reports.
10. At completion, provide a summary of files created, commands run, results, known limitations, and any decisions requiring user approval.

---

## 1. Target repository layout

Use this as the intended structure. Add only files justified by the implementation and the chosen tooling.

```text
basari-ai/
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   ├── ISSUE_TEMPLATE/
│   └── pull_request_template.md
├── .specify/
│   ├── memory/
│   │   └── constitution.md
│   ├── scripts/
│   └── templates/
├── specs/
│   └── 001-repository-foundation/
│       ├── spec.md
│       ├── plan.md
│       ├── tasks.md
│       └── checklists/
├── frontend/
│   ├── app/
│   ├── public/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── package.json
│   ├── pnpm-lock.yaml
│   ├── tsconfig.json
│   └── next.config.*
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── pyproject.toml
│   └── README.md
├── infrastructure/
│   ├── docker/
│   └── local/
├── docs/
│   ├── architecture/
│   ├── development/
│   └── operations/
├── .editorconfig
├── .gitignore
├── .env.example
├── docker-compose.yml
├── README.md
└── LICENSE (only if owner chooses a license; do not add one by default)
```

The exact package files may differ based on the selected tooling. Do not create empty folders without a purpose.

---

## 2. Proposed technical baseline

These are recommended defaults for Feature 001. Confirm them during `/speckit-clarify` or flag a conflict before implementation.

| Area | Proposed baseline | Notes |
|---|---|---|
| Node.js | 20 LTS | Pin through `.nvmrc` or equivalent |
| Frontend | Next.js 14.x + TypeScript | App Router; do not upgrade to Next.js 15/16 |
| Package manager | pnpm | Pin exact version through `packageManager` |
| Python | 3.11+ | Pin a supported version for local and container builds |
| Python tooling | uv | Lock dependencies reproducibly |
| API | FastAPI + Uvicorn | Keep app factory/entry point simple |
| Backend tests | pytest | Add a minimal route test |
| Frontend checks | ESLint, TypeScript, Next build | Use versions compatible with Next.js 14 |
| Containers | Docker multi-stage where useful | Separate frontend and backend images |
| CI | GitHub Actions | PR and default-branch push |
| Local orchestration | Docker Compose | App services; Supabase optional/not required here |
| Default branch | `main` | Configure branch protection in GitHub UI separately |
| Supabase | CLI scaffolding only if needed | No remote project creation in Feature 001 |

Do not select “latest” package versions blindly. Choose mutually compatible, supported versions and lock them.

---

## 3. Architecture and runtime design

### 3.1 Frontend

- Next.js 14.x App Router.
- TypeScript enabled.
- Minimal landing/status page only; no product dashboard.
- No secrets or privileged configuration in `NEXT_PUBLIC_*`.
- Runtime configuration must be explicit and documented.
- Container listens on the configured port (default `3000`) and binds to `0.0.0.0`.
- Add a simple route suitable for container health probing, such as `/api/health` or a minimal app route. It must not expose environment variables or internal diagnostics.

### 3.2 Backend

- FastAPI application under `backend/app/`.
- `GET /health` returns a simple liveness response.
- `GET /ready` returns process readiness only in this feature. Do not add real Supabase dependency checks yet.
- API routes should have a clear versioning direction. A `/api/v1` prefix may be documented, but avoid building an unnecessary routing framework for two health endpoints.
- OpenAPI docs may remain enabled in development. Decide whether to disable or protect them in production in a later security feature; do not expose sensitive data in schemas.
- Bind to `0.0.0.0` in the container.
- Add pytest tests for the health and readiness routes.

### 3.3 Container separation

- `frontend/Dockerfile` builds and runs the Next.js app independently.
- `backend/Dockerfile` builds and runs FastAPI independently.
- Build contexts must be explicit and reproducible.
- Add `.dockerignore` files to avoid copying `.git`, local environment files, caches, and unnecessary artifacts.
- Use non-root runtime users where practical.
- Do not bake secrets into image layers or build arguments.
- Do not depend on container-local storage for durable data.
- Expose documented ports and health-check behavior.
- Keep container startup commands deterministic.

### 3.4 Local orchestration

Provide a root `docker-compose.yml` to run frontend and backend together for local development or smoke testing.

- Frontend reaches backend through a documented service URL.
- Do not assume browser-side code can resolve Docker service names; distinguish server-side and browser-side URLs.
- Avoid introducing a reverse proxy unless required by the chosen local workflow.
- Supabase local stack is optional and should not be a mandatory dependency for this foundation feature.
- Document native development commands as an alternative to Docker Compose.

### 3.5 Bunny Magic Containers readiness

Prepare deployable images and document what must be verified on Bunny. Do not claim deployment compatibility until validated.

Document:
- image build command and image tags;
- expected listening port;
- startup command;
- environment-variable injection requirements;
- health-check path and expected response;
- stateless filesystem assumption;
- frontend-to-backend URL configuration;
- any open platform-specific questions.

Do not create Bunny resources or deploy images in this feature.

---

## 4. Work breakdown and phases

### Phase 0 — Repository inspection and decisions

**Tasks**
- Confirm current directory, Git repository state, branch, and existing files.
- Read `.specify/memory/constitution.md` and Feature 001 artifacts.
- Confirm Node, Python, Docker, Git, uv, and pnpm availability.
- Record chosen versions and package managers.
- Identify unresolved decisions; ask user rather than guessing.

**Exit gate**
- No existing work will be overwritten.
- Toolchain versions are documented.
- Any blocking decisions are resolved.

### Phase 1 — Repository hygiene and conventions

**Tasks**
- Add `.gitignore` for Node, Next.js, Python, virtual environments, test caches, IDE files, Docker local artifacts, `.env*` (while allowing `.env.example`).
- Add `.editorconfig`.
- Add root README skeleton and contribution guidance.
- Add PR template and issue templates if useful.
- Add directory structure with purposeful READMEs where needed.
- Ensure no secrets, local databases, build output, or private keys are tracked.

**Validation**
- `git status --short`
- `git check-ignore` against sample `.env`, Python cache, and frontend build paths.
- Search tracked files for accidental secret-like values.

### Phase 2 — Frontend scaffold

**Tasks**
- Scaffold Next.js 14.x App Router in `frontend/`.
- Use TypeScript and the agreed package manager.
- Keep UI minimal: Basari AI name, a simple “foundation ready” message, and no fake product features.
- Add a health route suitable for container probes.
- Add scripts for dev, build, start, lint, and type checking.
- Add a lockfile and pin the package manager version.
- Document frontend environment variables in `frontend/.env.example` if frontend-specific values are needed.

**Validation**
- Install from lockfile.
- Run lint.
- Run typecheck.
- Run production build.
- Start app and verify homepage and health route.

### Phase 3 — Backend scaffold

**Tasks**
- Create FastAPI app under `backend/app/`.
- Add liveness `/health` and process readiness `/ready`.
- Add a small pytest suite.
- Configure dependency metadata and lock file using uv.
- Add formatting/lint tooling (recommended Ruff) and type checking (recommended mypy or pyright; choose one).
- Ensure no Supabase, AI provider, or auth integration is added.
- Add `backend/.env.example` only if configuration is required.

**Validation**
- Create/sync environment from lock.
- Run Ruff format check and lint.
- Run type checker.
- Run pytest.
- Start API and verify health/readiness responses.

### Phase 4 — Independent Docker images

**Tasks**
- Create frontend Dockerfile with reproducible dependency install and production runtime.
- Create backend Dockerfile with locked dependency install and production server.
- Add `.dockerignore` for both.
- Ensure images run as non-root where practical.
- Ensure runtime binds to `0.0.0.0`.
- Keep secrets out of build layers.
- Add documented image build commands.

**Validation**
- `docker build -t basari-ai-frontend:local ./frontend`
- `docker build -t basari-ai-backend:local ./backend`
- Run each container independently.
- Probe health routes.
- Inspect image configuration and logs for accidental secrets.
- Verify one container can be rebuilt without requiring the other image.

### Phase 5 — Local orchestration and developer experience

**Tasks**
- Add root Docker Compose configuration for frontend and backend.
- Use service DNS only for container-to-container calls.
- Document how browser-side requests reach the backend.
- Add health dependencies only if they are supported and necessary.
- Document native run commands as an alternative.
- Add clear commands for install, start, stop, logs, test, lint, and build.
- Do not require Supabase for baseline startup.

**Validation**
- Start both services from a clean checkout using documented commands.
- Verify frontend and backend health.
- Stop services cleanly.
- Confirm no durable state is stored in containers.

### Phase 6 — CI quality gates

**Tasks**
- Add GitHub Actions workflow for pull requests and pushes to `main`.
- Run frontend install from lockfile, lint, typecheck, and build.
- Run backend dependency sync, Ruff checks, type check, and pytest.
- Build both Docker images in CI.
- Add a secret-scanning check using an approved GitHub-native or well-maintained action; pin third-party actions to immutable commit SHAs where practical.
- Use least-privilege workflow permissions.
- Do not require production secrets.
- Do not publish images or deploy in this feature.

**Validation**
- Run equivalent checks locally.
- Trigger CI through a test branch/PR when repository access is available.
- Confirm failures are blocking and visible.
- Confirm CI does not print environment secrets.

### Phase 7 — Documentation and Bunny deployment notes

**Tasks**
- Complete root README with prerequisites and exact commands.
- Add architecture overview and component responsibility boundaries.
- Document environment variables and safe handling.
- Document local development, test, lint, build, and container commands.
- Document health endpoints.
- Add Bunny Magic Containers deployment-readiness checklist and unresolved assumptions.
- Add troubleshooting for common Docker, Node, Python, and port errors.
- Document that deployment itself is not performed in Feature 001.

**Validation**
- Follow documentation from a clean checkout.
- Have a second developer or a clean environment execute the steps if possible.
- Fix every missing or ambiguous instruction discovered.

### Phase 8 — Final verification and handoff

**Tasks**
- Run all frontend checks.
- Run all backend checks.
- Build both container images.
- Run local smoke tests.
- Review `git diff`, `git status`, and tracked file list.
- Check for secrets and accidental scope creep.
- Confirm all acceptance scenarios are covered.
- Produce implementation report.

**Exit gate**
- All required checks pass, or each remaining failure is explicitly documented with owner and reason.
- No out-of-scope product feature exists.
- User reviews the final diff and authorizes any commit/push.

---

## 5. Acceptance criteria traceability

| ID | Acceptance | Evidence |
|---|---|---|
| AC-01 | Clean clone can be set up using README | Setup walkthrough |
| AC-02 | Frontend runs and displays a minimal status page | Browser smoke test |
| AC-03 | Backend health and readiness routes work | pytest + HTTP smoke test |
| AC-04 | Frontend Docker image builds independently | Docker build log |
| AC-05 | Backend Docker image builds independently | Docker build log |
| AC-06 | Compose starts both services | Compose smoke test |
| AC-07 | CI runs frontend/backend checks and image builds | Successful GitHub Actions run |
| AC-08 | Local environment files are ignored | `git check-ignore` evidence |
| AC-09 | No secrets are committed or exposed | Secret scan + diff review |
| AC-10 | Documentation is sufficient for clean setup | Clean-checkout walkthrough |
| AC-11 | Agent-neutral artifacts remain authoritative | Spec Kit files reviewed in PR |
| AC-12 | No out-of-scope product functionality is implemented | Diff and route review |

---

## 6. Suggested commands (adjust to actual scripts)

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

If the team chooses Pyright instead of mypy, update the plan and scripts consistently.

### Containers

```bash
docker build -t basari-ai-frontend:local ./frontend
docker build -t basari-ai-backend:local ./backend
docker compose config
docker compose up --build
docker compose down
```

### Git hygiene

```bash
git status --short
git diff --check
git diff --stat
```

---

## 7. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Next.js version drifts beyond 14.x | Pin compatible package versions and verify `next` version in CI |
| Frontend and backend URLs differ between server/browser/container contexts | Document separate URL semantics and test local Compose |
| Docker build works only on developer machine | Use lockfiles, clean build contexts, and CI image builds |
| Secrets accidentally enter repository or image | `.gitignore`, `.dockerignore`, secret scan, no secret build args |
| Antigravity implements future features prematurely | Explicit scope exclusions and phase gates |
| Bunny runtime assumptions are wrong | Document and validate platform-specific requirements before deployment |
| CI action supply-chain risk | Least-privilege permissions and pin third-party actions |
| Toolchain version mismatch | Pin versions and document prerequisites |

---

## 8. Required final report from Antigravity

At completion, produce:

1. **Summary:** what was implemented and what was deliberately not implemented.
2. **Repository tree:** final relevant structure.
3. **Changed files:** grouped by frontend, backend, infrastructure, CI, docs.
4. **Toolchain:** actual Node, pnpm, Python, uv, Docker versions used.
5. **Validation table:** command, pass/fail, concise evidence.
6. **Container results:** exact build commands and outcomes.
7. **Security review:** ignored files, secret scan result, runtime user, exposed ports.
8. **Acceptance mapping:** AC-01 through AC-12 with evidence.
9. **Open issues:** anything requiring Ahmed's decision.
10. **Git state:** branch, working tree status, commits (if any); do not commit unless authorized.

**Do not mark Feature 001 complete until the acceptance criteria are evidenced and the user has reviewed the result.**
