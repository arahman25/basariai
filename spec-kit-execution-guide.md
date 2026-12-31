# Spec Kit execution guide — Feature 001

Use the commands below inside your configured coding agent after initializing the repository with Spec Kit. Do not start implementation until the specification, plan, and tasks have been reviewed.

## 1. Initialize the repository (PowerShell)

```powershell
uv tool install specify-cli
specify init basari-ai --integration none
cd basari-ai
specify check
specify version
```

If the repository directory already exists, do not overwrite it. Run the initialization from the appropriate parent directory only once.

## 2. Add the constitution

Copy `constitution.md` into `.specify/memory/constitution.md`, review it, and then run:

```text
/speckit-constitution
```

Use the proposed constitution as the baseline. Resolve any generated conflicts before proceeding.

## 3. Specify the feature

Run:

```text
/speckit-specify
```

Use this instruction:

> Create Feature 001: Repository and Development Foundation. Use the supplied `specs/001-repository-foundation/spec.md` as the source brief. Focus on user-visible outcomes, requirements, scope boundaries, and testable acceptance scenarios. Do not prescribe implementation details that belong in the plan. Preserve all out-of-scope exclusions, especially authentication, workspaces, BYOK, Gemini, and content generation. Identify ambiguity instead of silently inventing decisions.

## 4. Clarify

Run:

```text
/speckit-clarify
```

Resolve the six questions in the feature brief. Recommended starting defaults:
- Node.js 20 LTS.
- Python 3.11 or newer, with `uv`.
- pnpm for frontend package management, subject to confirmation.
- Local Supabase optional for this foundation feature; no production Supabase project provisioning.
- Initial readiness endpoint checks process readiness only.
- CI builds and validates images but does not publish them.
- `main` as default branch; branch protection configured in GitHub settings.

## 5. Plan

Run:

```text
/speckit-plan
```

Technical constraints for the plan:
- Frontend: Next.js 14.x App Router.
- Backend: Python FastAPI.
- Supabase: auth, PostgreSQL, Vault, and storage in later features; do not implement them here.
- Frontend and backend have separate Dockerfiles and separate container lifecycles.
- Bunny Magic Containers is the intended hosting platform, but document deployment assumptions and validate them rather than inventing platform-specific configuration.
- Keep a modular monolith in one repository.
- GitHub Actions for CI.
- Use the existing project architecture documents as constraints; raise conflicts for review.

## 6. Review checklist and tasks

Run in order:

```text
/speckit-checklist
/speckit-tasks
/speckit-analyze
```

Ensure tasks are sequenced so that repository setup, frontend scaffold, backend scaffold, Docker builds, CI, and documentation can be validated independently. Ensure each task has a clear verification step.

## 7. Implementation gate

Do not run `/speckit-implement` until:
- the feature specification is approved,
- clarification answers are recorded,
- the plan is approved,
- task dependencies and acceptance coverage are reviewed,
- architecture conflicts are resolved.

After approval, implement in small increments and run the relevant checks after each increment.

## 8. Agent switching

The repository is initialized agent-neutral. When using a supported agent locally:

```powershell
specify integration switch claude
# or
specify integration switch agy
```

Before committing shared repository changes, return to the agent-neutral state:

```powershell
specify integration switch none
```

Review `git diff` before committing. Do not commit local agent state or generated files unless the team deliberately decides they belong in source control. GLM-4.7 is a model used through Claude Code; use the Claude integration when running that workflow.
