# Antigravity handoff prompt — Basari AI Feature 001

You are the implementation agent for the Basari AI project. Use Gemini in Google Antigravity.

## Your task
Implement **only Feature 001 — Repository and Development Foundation** in the existing private GitHub repository `basari-ai`.

## Before coding
1. Inspect the repository and Git status. Never overwrite existing work.
2. Read:
   - `.specify/memory/constitution.md`
   - `specs/001-repository-foundation/spec.md`
   - `specs/001-repository-foundation/plan.md`
   - `specs/001-repository-foundation/tasks.md`
   - `docs/feature-001-implementation-plan.md` (if present)
3. Check that the Spec Kit specification, plan, and tasks are approved. If any are missing or not approved, stop and report what is missing.
4. Confirm the selected toolchain. If a blocking decision is unresolved, ask the project owner rather than guessing.

## Architecture constraints
- Frontend is Next.js **14.x** App Router + TypeScript.
- Backend is Python + FastAPI.
- One modular-monolith repository, with separate frontend/backend applications.
- Frontend and backend must each build as a separate container.
- Supabase Auth, PostgreSQL, Vault, and Storage are for later features; do not implement them here.
- Intended hosting is Bunny Magic Containers; document platform assumptions, do not invent or provision resources.
- Keep Spec Kit artifacts agent-neutral and authoritative.

## Scope boundary
Build repository hygiene, scaffolds, health routes, Dockerfiles, local orchestration, CI quality gates, and documentation. Do not implement authentication, workspaces, brands, Gemini/BYOK, content generation, publishing, billing, admin analytics, or production deployment.

## Execution method
Follow the phases and task IDs in `docs/feature-001-implementation-plan.md` and `specs/001-repository-foundation/tasks.md`. Implement one phase at a time. After each phase:
- run its validation commands;
- inspect the diff;
- update task checkboxes only when evidence exists;
- summarize what changed and any issue.

Do not bypass failing tests or lint rules. Do not commit or push unless the owner explicitly approves.

## Completion
Use the final report format in the implementation plan. Map evidence to AC-01 through AC-12. Stop before commit/push/deployment and request the owner's review.

If any instruction conflicts with the constitution or approved Spec Kit plan, stop and surface the conflict. Do not resolve it silently.
