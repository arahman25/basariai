# Feature Specification: Repository and Development Foundation

**Feature ID:** 001  
**Branch suggestion:** `001-repository-foundation`  
**Status:** Approved by project owner (2026-12-31)  
**Priority:** P0 — foundation

## 1. Summary

Establish the private `basari-ai` monorepo and a repeatable development foundation for the Basari AI application. The repository must support a Next.js 14.x frontend and a Python FastAPI backend, built and run as separate applications and deployable as separate containers.

This feature creates the project skeleton, engineering conventions, local developer workflow, baseline automated checks, and operational documentation. It does not deliver end-user product functionality.

## 2. User and business value

As a project maintainer and contributor, I need one clear, reproducible repository structure and development workflow so that different coding agents and developers can contribute safely without diverging architecture or breaking builds.

## 3. In scope

1. Establish the monorepo structure and repository conventions.
2. Add a Next.js 14.x App Router frontend scaffold.
3. Add a Python FastAPI backend scaffold.
4. Provide independent Dockerfiles and build instructions for frontend and backend.
5. Provide a local development orchestration option, with documented prerequisites and commands.
6. Add safe environment-variable examples; no real secrets.
7. Add baseline health/readiness endpoints and document their purpose.
8. Add formatting, linting, type-checking, tests, and production-build commands.
9. Add GitHub Actions CI for pull requests and pushes to the default branch.
10. Add contribution, setup, architecture, and troubleshooting documentation.
11. Add initial Supabase CLI/configuration scaffolding only if it can be done without creating production resources or implementing product authentication.
12. Add secret-handling and repository hygiene controls, including `.gitignore` and an appropriate secret-scanning check.

## 4. Out of scope

- User registration, login, OAuth, password reset, or session implementation.
- Workspace, membership, role, or brand functionality.
- Gemini integration, BYOK credential storage, or Supabase Vault access.
- Content generation, image generation, carousel generation, or social-network publishing.
- Production database schema beyond a deliberately empty migration baseline if required by tooling.
- Production deployment automation or live Bunny Magic Containers provisioning.
- Admin dashboard, billing, subscriptions, or analytics.
- Any real credentials, production endpoints, or customer data.

## 5. Functional requirements

**FR-001 — Monorepo structure:** The repository MUST contain clearly separated `frontend/`, `backend/`, `docs/`, and `infrastructure/` areas, plus shared project configuration where appropriate.

**FR-002 — Frontend scaffold:** The frontend MUST use Next.js 14.x with the App Router and provide a minimal page that confirms the application is running.

**FR-003 — Backend scaffold:** The backend MUST use FastAPI and provide a minimal application entry point with documented health and readiness endpoints.

**FR-004 — Independent containers:** Frontend and backend MUST each have their own Dockerfile and independently buildable image. Neither image may depend on files created only in a developer's local machine.

**FR-005 — Local workflow:** A new contributor MUST be able to follow the README to install prerequisites, configure local environment files, start the applications, run checks, and stop the local environment.

**FR-006 — Configuration safety:** The repository MUST include `.env.example` files with placeholder values only. Real `.env` files and secret material MUST be excluded from version control.

**FR-007 — Automated quality checks:** CI MUST run the agreed frontend and backend formatting/lint/type/test/build checks. CI MUST fail when a required check fails.

**FR-008 — Pull request quality gate:** Pull requests MUST receive automated checks, and the repository MUST include a pull request template describing scope, validation, and risk.

**FR-009 — Health verification:** The backend MUST expose a lightweight health endpoint and a readiness endpoint whose checks are explicitly documented. The frontend MUST have a minimal route suitable for a container health check, without exposing sensitive configuration.

**FR-010 — Documentation:** A contributor MUST be able to find setup, commands, repository layout, environment variables, test strategy, and architecture boundaries in repository documentation.

**FR-011 — Stateless runtime:** Application containers MUST not rely on local container storage for durable application data.

**FR-012 — Agent-neutral source of truth:** Repository instructions and feature artifacts MUST remain usable by multiple supported coding agents. Agent-specific generated files MUST not become the authoritative product specification.

## 6. Non-functional requirements

- Keep frontend and backend build/run lifecycles independent.
- Pin or constrain runtime and dependency versions reproducibly.
- Avoid unnecessary infrastructure and dependencies.
- Do not add service-role credentials or privileged Supabase keys to frontend configuration.
- Ensure CI does not require production secrets.
- Document platform-specific assumptions rather than inventing Bunny deployment behavior.
- Prefer accessible, responsive starter UI without introducing unnecessary design-system scope.

## 7. Acceptance scenarios

### Scenario A — Clone and setup
Given a contributor has the documented prerequisites, when they clone the repository and follow the README, then they can configure and start both applications without undocumented steps.

### Scenario B — Independent builds
Given the repository is checked out, when the contributor builds the frontend image and backend image separately, then both builds complete without relying on a running production service.

### Scenario C — Health checks
Given both applications are running, when the documented health routes are requested, then each returns the documented success response and does not disclose secrets.

### Scenario D — CI validation
Given a pull request changes frontend or backend code, when GitHub Actions runs, then the relevant lint, type, test, and build checks execute and report their results.

### Scenario E — Secret hygiene
Given a contributor follows the documented environment setup, when they create local environment files, then those files are ignored by Git and only placeholder examples are tracked.

### Scenario F — Agent interoperability
Given a contributor uses Claude Code or Google Antigravity, when they read the repository's feature artifacts and instructions, then the approved specification remains the same source of truth regardless of agent.

## 8. Key decisions (resolved 2026-12-31)

1. Runtime versions and Python tooling: Node.js 20 LTS, Python 3.11+, `uv` for Python, Ruff for lint/format, `mypy` for backend static type checking.
2. Frontend package manager: `pnpm` (pinned via `packageManager` field).
3. Local Supabase: **not** required for Feature 001 default local Compose startup; deferred to later features as optional profile.
4. Readiness semantics: process-only readiness (`GET /ready`) in Feature 001; external dependency checks deferred to later features.
5. CI Docker builds: build and validate both images only; defer registry publishing and deployment.
6. GitHub default branch: `main` (branch protection to be configured in GitHub UI separately).

## 9. Definition of done

- Approved Spec Kit artifacts exist for this feature.
- Repository skeleton and both application scaffolds are implemented.
- Frontend and backend Docker images build independently.
- Local setup instructions are verified from a clean checkout.
- CI checks pass on a representative pull request.
- No real secrets or production resources are committed or provisioned.
- Documentation and repository templates are complete.
- No out-of-scope product features are implemented.
