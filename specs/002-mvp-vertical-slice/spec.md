# Feature 002–006 Specs — Basari AI Text-First Instagram MVP

**Status:** Approved by project owner (2026-12-31)
**Scope decisions recorded:**
- **MVP format:** Text-first Instagram content (captions, hashtags, variations, edit & save history). Image generation, carousels, ads, Reels scripts, content calendars, and infographics deferred post-MVP.
- **Ownership model:** Personal user-owned brands (`user_id` + PostgreSQL RLS). Schema keeps nullable/extensible ownership semantics so workspaces/agencies can be added cleanly later without breaking user-owned rows.
- **Languages:** English (`en`, LTR), Modern Standard Arabic (`ar-msa`, RTL), and Egyptian Arabic (`ar-eg`, RTL) from day one.
- **BYOK AI providers:** Supports **OpenAI (default)** and **Google Gemini (optional)**. One personal API key per provider per user, validated and stored server-side via Supabase Vault; never returned to the browser; missing/invalid key blocks generation (no platform key fallback). Consumer ChatGPT Go / Gemini Pro web subscriptions do not expose API keys and are not used.
- **Hosting & zero added cost:** Deployed as two Docker containers behind **Nginx** on the owner's existing Ubuntu VPS (`basari.asterisk-eg.io` + `api.basari.asterisk-eg.io`), paired with Supabase Free Tier. Bunny Magic Containers and GHCR image publishing were rolled back and removed.

## Vertical slice features
- **002 — Authentication & Profile (`specs/002-auth-profile/`):** Supabase Auth (signup/login/logout/password reset), backend JWT verification (HS256 / JWKS), `profiles` table + RLS, `GET/PATCH /api/v1/profile`, `X-Request-ID` correlation.
- **003 — BYOK OpenAI & Gemini Credentials:** `provider_credentials` metadata table + Supabase Vault SQL functions (`service_role` only), `GET /api/v1/credentials`, `GET/PUT/DELETE /api/v1/credentials/{provider}`, server-side key validation, safe error mapping.
- **004 — Brand Kits:** `brands` table + RLS, `GET/POST /api/v1/brands`, `GET/PATCH/DELETE /api/v1/brands/{id}`, brand context snapshot captured at generation time.
- **005 — Instagram Content Generation & History:** `generations` table + RLS, replaceable `AIProviderAdapter` + Google Gemini REST adapter, idempotency keys, variation output validation, edit/save, search/filter/pagination, regenerate, cross-tenant denial tests.
- **006 — Super Admin Analytics & Launch Readiness:** `audit_logs` table, `GET /api/v1/admin/analytics` (aggregate-only, `super_admin` RBAC, includes `generations_by_provider`), production fail-closed config check, full VPS + Nginx launch runbook for `basari.asterisk-eg.io` + `api.basari.asterisk-eg.io`.
