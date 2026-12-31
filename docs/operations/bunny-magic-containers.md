# Bunny Magic Containers — Deployment Readiness Checklist

> **Important:** Feature 001 does **not** provision Bunny resources, push images to a registry, or deploy to production. This document captures container contracts and assumptions that must be verified against Bunny Magic Containers before the first deployment feature.

## Image contracts

| Property | Frontend | Backend |
|---|---|---|
| Build command | `docker build -t basari-ai-frontend:local ./frontend` | `docker build -t basari-ai-backend:local ./backend` |
| Build context | `./frontend` | `./backend` |
| Listening address | `0.0.0.0` | `0.0.0.0` |
| Default port | `3000` (`PORT` env var) | `8000` |
| Startup command | `node server.js` (Next.js standalone) | `uvicorn app.main:app --host 0.0.0.0 --port 8000` |
| Runtime user | `nextjs` (non-root, UID 10001) | `appuser` (non-root, UID 10001) |
| Health check path | `GET /api/health` → `200 {"status":"ok"}` | `GET /health` → `200 {"status":"ok"}` |
| Readiness path | — | `GET /ready` → `200 {"status":"ready"}` (process-only in F001) |
| Filesystem state | Stateless (no durable local storage) | Stateless (no durable local storage) |

## Environment variables (to be injected at runtime — never baked into image layers)

### Frontend
- `NODE_ENV=production`
- `HOSTNAME=0.0.0.0`
- `PORT=3000`
- `NEXT_PUBLIC_API_BASE_URL` — public HTTPS URL of the backend API (browser-facing; note that `NEXT_PUBLIC_*` values are inlined at build time by Next.js unless fetched dynamically at runtime).
- `INTERNAL_API_BASE_URL` — server-only URL if server components/routes call the backend over private networking.

### Backend
- `APP_ENV` — e.g., `staging` or `production`
- `APP_NAME` — display name for OpenAPI metadata
- `APP_VERSION` — release version
- `CORS_ALLOWED_ORIGINS` — comma-separated list of exact allowed frontend HTTPS origins

## Open platform assumptions to verify before deploying
1. **Container registry:** Confirm whether images will be pushed to GHCR, Bunny's registry, or another private registry, and how pull credentials are configured.
2. **Health probe behavior:** Confirm whether Bunny Magic Containers uses Dockerfile `HEALTHCHECK`, platform-configured HTTP probes, or both, and confirm expected timeout/interval/failure thresholds.
3. **Private service-to-service networking:** Confirm whether frontend server-side calls can reach the backend via internal DNS or must go over public HTTPS.
4. **Build-time vs runtime public env vars:** Confirm build pipeline strategy for `NEXT_PUBLIC_API_BASE_URL` (separate staging/production builds vs runtime configuration endpoint).
5. **TLS & custom domains:** Confirm HTTPS termination, forwarded headers (`X-Forwarded-For`, `X-Forwarded-Proto`), and domain routing for both containers.
6. **Non-root UID compatibility:** Verify Bunny runtime supports containers running as UID `10001`.
7. **OpenAPI docs exposure:** Decide in a later security feature whether `/docs` and `/openapi.json` should be disabled or protected in production.
8. **CPU architecture:** Confirm whether Bunny requires `linux/amd64` (standard) or supports `linux/arm64` multi-arch images.
9. **Scaling / shutdown:** Confirm graceful shutdown signal (`SIGTERM`) and drain timeout behavior.

## Not done in Feature 001
- No Bunny account, app, endpoint, or registry was created.
- No production secrets were created or configured.
- No deployment workflow exists in `.github/workflows/`.
