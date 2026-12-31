## Summary
<!-- Briefly describe what changed and which feature/spec ID it belongs to (e.g., Feature 001). -->

## Scope
- [ ] Changes stay strictly within the approved feature specification and plan.
- [ ] No unapproved dependencies, infrastructure, or out-of-scope product features were added.

## Validation performed
<!-- List the exact commands run and their results. Do not claim unrun checks passed. -->
- [ ] Frontend checks (`pnpm install --frozen-lockfile`, `pnpm lint`, `pnpm typecheck`, `pnpm build`)
- [ ] Backend checks (`uv sync --locked`, `uv run ruff format --check .`, `uv run ruff check .`, `uv run mypy app`, `uv run pytest`)
- [ ] Container builds (`docker build` for frontend and/or backend)
- [ ] Not applicable / explain:

## Security and hygiene checklist
- [ ] No real secrets, tokens, or `.env` files committed.
- [ ] No privileged/server-only config exposed via `NEXT_PUBLIC_*`.
- [ ] Documentation updated if setup, env vars, endpoints, or operations changed.

## Risk and rollback
<!-- Describe any behavioral, security, or deployment risks and how to roll back safely. -->

## Linked spec / issue
<!-- Link Spec Kit feature doc or GitHub issue. -->
