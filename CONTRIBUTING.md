# Contributing to Basari AI

Thank you for contributing to Basari AI. Follow these guidelines to keep the repository clean, reproducible, and aligned with the project constitution.

## Workflow
1. Read `.specify/memory/constitution.md` and the active feature artifacts under `specs/`.
2. Create a feature branch from `main` (e.g., `002-feature-name`).
3. Implement only approved scope. Do not introduce unapproved dependencies, infrastructure, or cross-feature changes.
4. Run all checks for every component you changed (frontend, backend, containers).
5. Open a pull request using `.github/pull_request_template.md`.

## Security rules
- Never commit `.env` files, credentials, API keys, service-role keys, or customer data.
- Never place server-only secrets in `NEXT_PUBLIC_*` environment variables.
- Do not bypass failing lint, type-check, test, or security-scan checks.

## Specs and architecture
- Spec Kit artifacts under `.specify/` and `specs/` are agent-neutral and authoritative.
- Record material architecture decisions as ADRs in `docs/architecture/decisions/`.
