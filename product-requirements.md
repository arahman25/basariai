# Basari AI --- Product Requirements Document (PRD)

**Status:** Draft 0.1 --- requires product-owner clarification\
**Domain:** `basari.asterisk-eg.io` (API: `api.basari.asterisk-eg.io`)\
**Date:** 2026-12-31

## 1. Executive summary

Basari AI is a multi-tenant SaaS platform that helps individuals,
businesses, creators, and marketing agencies create brand-aware
social-media content with generative AI.

Users bring their own Google Gemini API key (BYOK). Basari AI provides
the workspace, brand management, guided generation workflows, editing,
asset handling, and generation history. The initial product experience
is optimized for Instagram, with the content model designed to support
additional social platforms later.

The platform is intended to be free to use in its initial business
model; users pay their AI provider directly for API usage. No
subscription billing is assumed for the initial release.

## 2. Product vision and outcomes

### Vision

Make high-quality, on-brand social content creation accessible through a
simple workflow that remembers each brand's identity and lets users
control their own AI-provider credentials.

### Target customers

-   Individual creators and influencers.
-   Small businesses and entrepreneurs.
-   Marketing teams.
-   Agencies managing multiple client brands.

### Product outcomes

-   Reduce the effort required to create on-brand social content.
-   Improve consistency across posts for each brand.
-   Let users reuse brand information rather than re-entering it for
    every generation.
-   Keep AI-provider credentials and usage under each user's control.
-   Preserve generated work in a searchable history.

## 3. Product principles and differentiators

-   Brand-aware generation rather than generic prompts alone.
-   Support for Arabic and English, including a product direction that
    can accommodate Egyptian Arabic; exact language and dialect
    acceptance criteria remain to be confirmed.
-   Multiple content formats and social channels over time.
-   Text and visual content workflows.
-   BYOK and user-controlled provider credentials.
-   Multi-brand organization and, over time, agency/client
    collaboration.
-   Generation history and reuse.

## 4. Users, accounts, and access model

### 4.1 User model

A registered user authenticates through Supabase Auth and can manage
their own profile, Gemini credential, brand profiles, and generation
history.

### 4.2 Brand model

A user may create multiple brands. Each brand has its own identity and
content-generation context. A generation is associated with one selected
brand unless the user explicitly selects a brand-neutral flow.

### 4.3 Workspace model

The product direction includes a workspace/client hierarchy for agency
use. A candidate model is: - User - Workspace/organization - Workspace
membership - Brand/client profile - Generation and assets

The exact relationship between personal brands and workspace-owned
brands is an open decision. Do not implement the final schema until this
is clarified.

### 4.4 Roles

Candidate roles: - Platform Super Admin: global platform administration
and analytics. - Workspace Owner: workspace ownership and member/billing
controls if collaboration/billing is enabled. - Workspace Admin:
workspace configuration and member management. - Editor: create and edit
content. - Viewer: view permitted content and history.

Working interpretation of "Super Admin Only": only the Platform Super
Admin can access the global administration dashboard; workspace-level
roles remain available for collaboration. This interpretation requires
confirmation.

## 5. Core user journeys

### Journey A --- First-time setup

1.  User visits `basari.asterisk-eg.io`.
2.  User registers or signs in.
3.  User adds their own Gemini API key.
4.  System validates the credential without exposing or displaying the
    secret again.
5.  User creates their first brand.
6.  User is guided to create their first social post.

### Journey B --- Create content

1.  User selects a brand.
2.  User selects Instagram as the initial target platform.
3.  User chooses a content format and supplies a brief, objective,
    audience, language, and optional constraints.
4.  User chooses an available Gemini model where model selection is
    exposed.
5.  System generates content through the backend using the user's own
    credential.
6.  User reviews and edits the result.
7.  User saves the generation and associated assets to history.

### Journey C --- Reuse brand context

1.  User opens a brand.
2.  User reviews or edits brand information and visual identity.
3.  Future generations use the current brand context.
4.  Historical generations retain enough input/context metadata to
    explain how they were produced at the time.

### Journey D --- Review history

1.  User opens generation history.
2.  User filters by brand, platform, content type, status, or date
    (final filter set to be confirmed).
3.  User opens a prior generation.
4.  User can copy, edit, duplicate, or regenerate where supported.

## 6. Functional requirements

Priorities: **P0** = required foundation/MVP; **P1** = desired MVP
capability subject to validation; **P2** = later release.

### 6.1 Authentication and profile

-   **FR-AUTH-001 (P0):** Users can register, sign in, sign out, and
    recover access using Supabase Auth-supported flows.
-   **FR-AUTH-002 (P0):** Protected user data is accessible only to the
    authenticated user or explicitly authorized workspace members.
-   **FR-AUTH-003 (P0):** Users can manage basic profile settings.
-   **FR-AUTH-004 (P0):** Backend APIs verify user identity and
    authorization independently of frontend route protection.

### 6.2 BYOK and Gemini integration

-   **FR-AI-001 (P0):** A user can add, validate, update, and revoke
    their own Gemini API key.
-   **FR-AI-002 (P0):** Gemini credentials are used only by server-side
    backend code.
-   **FR-AI-003 (P0):** The system never returns a stored API key to the
    browser.
-   **FR-AI-004 (P0):** Provider errors are translated into safe,
    actionable user messages.
-   **FR-AI-005 (P0):** Generation records include provider/model
    identifiers and non-secret usage/status metadata when available.
-   **FR-AI-006 (P0):** The backend isolates provider-specific
    request/response handling behind an adapter/interface.
-   **FR-AI-007 (P1):** Users can select from supported Gemini models,
    subject to an approved model/capability matrix.
-   **FR-AI-008 (P1):** Users can view usage metadata for their own
    generations where Gemini exposes it.
-   **FR-AI-009 (P0):** A missing or invalid user key prevents provider
    generation; the system does not silently use a platform key.

### 6.3 Brand kit management

-   **FR-BRAND-001 (P0):** Users can create, view, update, and delete
    their authorized brand profiles.
-   **FR-BRAND-002 (P0):** A brand stores its name, description,
    audience, tone of voice, preferred language, and generation
    guidance.
-   **FR-BRAND-003 (P1):** A brand can store logo and other visual
    assets.
-   **FR-BRAND-004 (P1):** A brand can store colors, typography
    preferences, and visual-style guidance.
-   **FR-BRAND-005 (P1):** Brand context is incorporated into generation
    requests.
-   **FR-BRAND-006 (P0):** A user cannot access or modify another user's
    private brand without explicit authorization.
-   **FR-BRAND-007 (P1):** Users can preview and edit brand details
    before saving.

### 6.4 Social content generation

-   **FR-GEN-001 (P0):** Users can generate Instagram-oriented social
    content using a selected brand.
-   **FR-GEN-002 (P0):** Users can provide a brief and relevant
    generation constraints.
-   **FR-GEN-003 (P0):** Users can review and edit generated text before
    saving.
-   **FR-GEN-004 (P0):** The system records generation status,
    timestamps, selected brand, target platform, provider/model, and
    safe request metadata.
-   **FR-GEN-005 (P1):** Users can request multiple variations.
-   **FR-GEN-006 (P1):** Users can generate captions and hashtags.
-   **FR-GEN-007 (P1):** Users can generate visual assets where the
    selected Gemini model/API supports the required image-generation
    capability.
-   **FR-GEN-008 (P1):** Users can create carousel content.
-   **FR-GEN-009 (P1):** Users can create advertisement creatives.
-   **FR-GEN-010 (P1):** Users can generate Reels/video scripts.
-   **FR-GEN-011 (P1):** Users can generate content-calendar
    suggestions.
-   **FR-GEN-012 (P1):** Users can create infographic concepts/assets.
-   **FR-GEN-013 (P2):** The system supports additional social platforms
    through platform-specific output profiles without duplicating core
    generation logic.
-   **FR-GEN-014 (P1):** Users can choose supported output language and
    tone.

**Scope note:** The product owner has expressed broad interest in all
proposed content capabilities, but the exact MVP content-format set has
not yet been confirmed. P1 items are candidates, not an approved
commitment. Gemini image-generation capability and model availability
must be verified during technical planning.

### 6.5 Generation history

-   **FR-HIST-001 (P0):** Users can list and open their own authorized
    generation records.
-   **FR-HIST-002 (P0):** Users can inspect the generated output and its
    associated brand/platform metadata.
-   **FR-HIST-003 (P1):** Users can search and filter history.
-   **FR-HIST-004 (P1):** Users can duplicate or regenerate a prior
    request.
-   **FR-HIST-005 (P0):** Users cannot access another user's history
    without explicit authorization.

### 6.6 Workspace and agency collaboration

-   **FR-WS-001 (P1):** The data model supports workspaces/organizations
    and memberships.
-   **FR-WS-002 (P1):** Workspace members can access only resources
    permitted by their assigned role.
-   **FR-WS-003 (P1):** Workspace owners/admins can manage membership,
    subject to approved permissions.
-   **FR-WS-004 (P1):** A workspace can manage multiple client/brand
    profiles.
-   **FR-WS-005 (P1):** The product supports personal brands and
    workspace-owned brands without ambiguous ownership.

**Scope note:** Multi-tenant readiness is a foundation requirement. Full
team collaboration and agency administration may be phased after the
first single-user workflow.

### 6.7 Platform administration and analytics

-   **FR-ADMIN-001 (P1):** Only authorized Platform Super Admins can
    access global administration.
-   **FR-ADMIN-002 (P1):** Admin analytics include user counts, active
    users, workspaces, generation volume, provider/model distribution,
    success/failure rates, and system health.
-   **FR-ADMIN-003 (P1):** Admin views must not expose users' plaintext
    provider credentials or private content unless a separately approved
    support/privacy policy permits access.
-   **FR-ADMIN-004 (P1):** Administrative actions are auditable.
-   **FR-ADMIN-005 (P1):** Revenue/subscription metrics are excluded
    from the initial free/BYOK model unless monetization is later
    approved.

## 7. Non-functional requirements

### Security and privacy

-   Tenant isolation is enforced in PostgreSQL RLS and backend
    authorization.
-   Supabase service-role secrets and provider keys remain server-side.
-   Provider credentials are encrypted/managed using the approved
    secret-storage design; the exact per-user Vault implementation must
    be validated in the technical plan.
-   Secrets are excluded from logs, traces, analytics, client payloads,
    and error responses.
-   Storage defaults to private access.
-   Destructive operations and administrative access are auditable.

### Reliability

-   Generation requests have explicit states: pending, processing,
    succeeded, failed, and (if cancellation is supported) cancelled.
-   Provider timeouts, rate limits, quota errors, and transient failures
    have defined behavior.
-   Retrying a request must not accidentally create duplicate billable
    provider calls without user-visible intent or idempotency controls.
-   Health and readiness checks exist for frontend/backend deployment.

### Performance and scalability

-   Define measurable performance budgets during planning and validate
    them with realistic workloads.
-   Paginate history and other potentially large collections.
-   Avoid loading large image binaries into application memory
    unnecessarily.
-   Use background processing for operations that exceed normal
    request/response limits.

### Accessibility and usability

-   Responsive layouts support desktop and mobile.
-   Forms provide validation and accessible labels.
-   Core workflows include loading, empty, success, failure, and retry
    states.
-   Keyboard navigation and sufficient contrast are required for primary
    workflows.

### Observability

-   Use structured logs with secret and personal-data redaction.
-   Correlate frontend/backend requests with request IDs.
-   Track generation latency, outcome, provider errors, and resource
    consumption without logging prompts or content unnecessarily.

## 8. Initial release proposal

### MVP candidate

1.  Authentication and profile.
2.  Add/validate/revoke personal Gemini API key.
3.  Create and manage multiple brand kits.
4.  Instagram-first content generation.
5.  Captions and hashtags.
6.  Review/edit/save generated text.
7.  Generation history.
8.  Basic global Super Admin analytics.
9.  Secure tenant isolation and deployment foundations.

### Candidate follow-on capabilities

-   Image generation and asset editing.
-   Carousel builder.
-   Advertisement creative workflows.
-   Reels/video scripts.
-   Content calendar.
-   Infographics.
-   Additional social platforms.
-   Full workspace membership and agency collaboration.

The release boundary must be confirmed before feature-level
specifications are created.

## 9. Out of scope for initial release

Unless separately approved: - Direct publishing to social networks. -
Social account OAuth integrations. - Post scheduling and inbox
management. - Social performance analytics sourced from platform APIs. -
Subscription billing and payment processing. - Shared platform-funded AI
usage. - Native mobile applications.

## 10. Success measures

Initial product analytics should measure: - Registration-to-first-brand
completion rate. - Registration-to-first-successful-generation rate. -
Weekly/monthly active users. - Generations per active user. - Generation
success/failure rate. - Time from generation request to result. - Repeat
usage by brand. - Brand-kit completion rate. - Provider error and
quota-failure rate.

Targets should be set after baseline measurement; do not invent targets
before usage data exists.

## 11. Assumptions and decisions recorded

1.  Product name/domain: Basari AI, `basari.asterisk-eg.io` (API: `api.basari.asterisk-eg.io`).
2.  Target customers: individuals, creators, businesses, and agencies.
3.  Initial social platform: Instagram; other platforms follow.
4.  Initial AI provider: Google Gemini.
5.  BYOK: each user supplies and owns their own provider key.
6.  Initial commercial model: free Basari platform; users pay Gemini
    directly. No subscription billing assumed.
7.  Project is greenfield.
8.  Frontend and backend deploy as separate Docker containers behind Nginx on the owner's existing Ubuntu VPS ($0 added hosting cost).
9.  Supabase provides Auth, PostgreSQL, Vault, and Storage.
10. Proposed workspace/client hierarchy is desired, but its precise MVP
    scope is unresolved.
11. "Super Admin Only" is interpreted as restricting the global admin
    dashboard to Platform Super Admins, not eliminating workspace roles.
12. The attached architecture sketch is a reference for user → multiple
    brands → generations.

## 12. Open questions --- blockers before detailed planning

### Product scope

-   Confirm which content formats are genuinely required in MVP:
    captions/hashtags, image generation, carousel, ads, Reels scripts,
    calendars, multiple variations, infographics.
-   Is the first launch Instagram-only, or should other platform output
    formats be available at launch?
-   Which languages are required at launch: English, Modern Standard
    Arabic, Egyptian Arabic, or all?
-   Is AI-generated image output a core MVP requirement or a follow-on
    feature?

### Account and tenancy

-   Can one login belong to multiple workspaces?
-   Are brands owned by an individual user, a workspace, or both?
-   Can workspace members use their own Gemini key for generations
    against workspace brands?
-   Does "Super Admin Only" mean only the global admin console is
    restricted, as assumed above?

### BYOK and generation

-   Is one Gemini key per user sufficient, or must users save multiple
    keys/projects?
-   Should users choose the Gemini model, or should Basari choose a
    default model?
-   Should generated images and outputs be retained indefinitely until
    user deletion, or is a retention policy required?

### Operations

-   Are GitHub repository and Supabase projects already created? Current
    working assumption: neither exists.
-   Confirm Development, Staging, and Production environments;
    recommended: all three, with separate Supabase projects for Staging
    and Production.
-   Confirm frontend/backend domains and API subdomain conventions.
-   Confirm whether Bunny Magic Containers will terminate TLS and how
    secrets/configuration will be injected.

## 13. Definition of PRD approval

This PRD is ready to move to detailed clarification when: - MVP content
formats are confirmed. - Personal-brand versus workspace-brand ownership
is settled. - Workspace membership and BYOK behavior are settled. -
Language requirements are settled. - Deployment environments and
repository status are confirmed.

After these decisions, create the first feature specification for the
platform foundation and then the vertical slice: authentication → Gemini
credential setup → first brand → first Instagram generation → saved
history.
