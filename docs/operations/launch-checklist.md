# Basari AI — Production Go-Live Runbook (`basarai.app`)

All application code, SQL migrations, RLS policies, Vault RPC helpers, Dockerfiles, and CI checks are ready in this repository. Follow these exact steps with your own Supabase, Bunny Magic Containers, and DNS accounts to go live safely.

## 1. Merge Pull Requests on GitHub
1. Merge `001-repository-foundation` → `main` (verify CI is green).
2. Merge `002-mvp-vertical-slice` → `main` (verify CI is green).
3. In **Settings → Branches**, protect `main` and require passing CI checks before merge.

## 2. Provision Supabase (Staging recommended, plus Production)
1. Create a Supabase project for **Production** (and optionally **Staging**).
2. Enable **Supabase Auth** (Email/Password) and confirm Site URL / Redirect URLs:
   - Site URL: `https://basarai.app`
   - Redirect URLs: `https://basarai.app/auth`
3. Verify the **Vault** extension (`supabase_vault`) is enabled in **Database → Extensions**.
4. Open **SQL Editor** and execute [`supabase/migrations/0001_initial_schema.sql`](../../supabase/migrations/0001_initial_schema.sql) once.
5. Collect these values from **Project Settings → API**:
   - `SUPABASE_URL` (public URL)
   - `SUPABASE_ANON_KEY` (browser-safe public key)
   - `SUPABASE_SERVICE_ROLE_KEY` (**server-only secret** — NEVER put in frontend!)
   - `SUPABASE_JWT_SECRET` (or rely on `SUPABASE_JWKS_URL`, automatically derived from `SUPABASE_URL`)
6. After registering your own account on `https://basarai.app/auth`, promote yourself to Platform Super Admin in SQL Editor:
   ```sql
   update public.profiles
   set role = 'super_admin'
   where id = '<YOUR_AUTH_USER_UUID>';
   ```

## 3. Build & push container images
Build both containers for `linux/amd64` and push to your chosen private registry (e.g., GHCR or Bunny registry):

```bash
# Backend (zero build secrets)
docker build --platform linux/amd64 -t <REGISTRY>/basari-ai-backend:v0.2.0 ./backend
docker push <REGISTRY>/basari-ai-backend:v0.2.0

# Frontend (ONLY public build args — never pass service-role key!)
docker build --platform linux/amd64 \
  --build-arg NEXT_PUBLIC_API_BASE_URL=https://api.basarai.app \
  --build-arg NEXT_PUBLIC_SUPABASE_URL=https://<PROJECT_REF>.supabase.co \
  --build-arg NEXT_PUBLIC_SUPABASE_ANON_KEY=<ANON_KEY> \
  -t <REGISTRY>/basari-ai-frontend:v0.2.0 ./frontend
docker push <REGISTRY>/basari-ai-frontend:v0.2.0
```

## 4. Deploy on Bunny Magic Containers
Deploy **two separate containers**:

### Backend service (`api.basarai.app`)
- Port: `8000`
- Health probe: `GET /health` → `200 {"status":"ok"}`
- Readiness probe: `GET /ready` → `200 {"status":"ready"}` (returns `503` if required prod env vars are missing!)
- Runtime environment variables:
  - `APP_ENV=production` *(disables `/docs`, enforces fail-closed Supabase config)*
  - `APP_NAME=Basari AI API`
  - `APP_VERSION=0.2.0`
  - `CORS_ALLOWED_ORIGINS=https://basarai.app`
  - `SUPABASE_URL=https://<PROJECT_REF>.supabase.co`
  - `SUPABASE_SERVICE_ROLE_KEY=<SERVICE_ROLE_SECRET>`
  - `SUPABASE_JWT_SECRET=<JWT_SECRET>` *(optional if using JWKS)*
  - `SUPABASE_JWT_AUDIENCE=authenticated`
  - `DEFAULT_GEMINI_MODEL=gemini-2.5-flash`
  - `ALLOWED_GEMINI_MODELS=gemini-2.5-flash,gemini-2.5-pro,gemini-2.0-flash`

### Frontend service (`basarai.app`)
- Port: `3000`
- Health probe: `GET /api/health` → `200 {"status":"ok"}`
- Runtime environment variables:
  - `NODE_ENV=production`
  - `HOSTNAME=0.0.0.0`
  - `PORT=3000`
  - `INTERNAL_API_BASE_URL=https://api.basarai.app`

## 5. DNS & TLS
- Point `basarai.app` to the Bunny frontend container endpoint with HTTPS enabled.
- Point `api.basarai.app` to the Bunny backend container endpoint with HTTPS enabled.

## 6. Post-launch smoke test
1. `GET https://api.basarai.app/health` → `200 {"status":"ok"}`
2. `GET https://api.basarai.app/ready` → `200 {"status":"ready"}`
3. `GET https://basarai.app/api/health` → `200 {"status":"ok"}`
4. `GET https://api.basarai.app/docs` → `404` (OpenAPI docs disabled in production)
5. Sign up a test user on `https://basarai.app/auth`.
6. Toggle **EN / فصحى / مصري** and confirm RTL layout flips cleanly.
7. Confirm `/generate` blocks generation before adding a Gemini key.
8. Add your personal Gemini key in `/settings`, confirm only `••••last4` displays, refresh page, confirm key is never sent back in network responses.
9. Create a brand kit in `/brands`, generate Instagram captions & hashtags in `/generate`, edit & save, confirm it appears in `/history`.
10. Register a second test user and confirm zero visibility of the first user's brand, key status, or history.
11. Confirm `/admin` returns forbidden for regular users and aggregate metrics only for your `super_admin` user.
