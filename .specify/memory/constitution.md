# Basari AI Constitution

**Status:** Approved baseline — ratified by project owner (2026-12-31).

## 1. Product and engineering principles
Basari AI is a production-grade, multi-tenant SaaS platform for creating social-media content. Prioritize user value, reliability, maintainability, security, and clear ownership of data.

## 2. Security and tenant isolation
- Treat tenant isolation as a foundational requirement, not a feature added later.
- Enforce authorization on the server and at the database boundary where applicable.
- Never expose provider credentials, service-role keys, Vault secrets, or privileged tokens to browser code.
- Do not log secrets, access tokens, or sensitive user content.
- Validate inputs and authorization for every protected API operation.
- Add automated tests for cross-tenant access denial as soon as tenant-scoped features are introduced.

## 3. Architecture
- Use a modular monolith in a single Git repository.
- Frontend: Next.js 14.x App Router.
- Backend: Python with FastAPI.
- Supabase provides authentication, PostgreSQL, Vault, and object storage.
- Deploy frontend and backend as separate containers.
- Keep clear boundaries between UI, API, domain logic, persistence, and AI-provider adapters.
- Avoid microservices unless an approved architecture decision record (ADR) demonstrates a concrete need.

## 4. Specifications and change control
- Create and review a feature specification, plan, and task list before implementation.
- Keep acceptance criteria testable and traceable to implementation and tests.
- Record material architecture decisions in `docs/architecture/decisions/`.
- Do not introduce infrastructure, dependencies, or scope not justified by an approved plan or ADR.
- Update documentation when behavior, interfaces, or operational procedures change.

## 5. Quality and delivery
- Use readable, typed, modular code and consistent formatting.
- Provide automated lint, type, unit, and build checks appropriate to each component.
- Do not suppress failing checks without documenting and approving the reason.
- Prefer reproducible builds and environment-based configuration.
- Never commit real credentials or environment-specific secrets.
- Keep containers stateless; durable data belongs in managed persistence services.

## 6. Internationalization and accessibility
- Plan for English, Modern Standard Arabic, and Egyptian Arabic.
- Support right-to-left layouts where language requires them.
- Build accessible, responsive interfaces and provide meaningful validation and error states.

## 7. AI and generated content
- Integrate AI providers through replaceable adapters and explicit capability definitions.
- Preserve traceability for generation requests, variants, and stored assets.
- Treat provider output as untrusted input and validate it before use.
- Keep user-provided provider keys isolated to their owner and protected server-side.

## 8. Agent responsibilities
- Read the active feature specification, plan, and tasks before changing code.
- Implement only approved scope.
- Add or update tests for changed behavior.
- Report commands run, results, limitations, and any deviations.
- Do not claim a test, deployment, or external action succeeded unless its result was observed.
