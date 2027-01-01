# Basari AI — Zero-Extra-Cost VPS Launch Runbook

Host **Basari AI** on your existing Ubuntu VPS (alongside `www.asterisk-eg.io` and `www.n8n.asterisk-eg.io`) with **Nginx**, **Supabase Free Tier**, and **BYOK OpenAI (default) + Gemini** — **$0/month in added hosting cost**.

## Subdomains & Local Ports (Zero conflict with existing sites)
| Service | Public URL | VPS localhost port |
|---|---|---|
| Frontend (Next.js 14) | `https://basari.asterisk-eg.io` | `127.0.0.1:3001` |
| Backend (FastAPI) | `https://api.basari.asterisk-eg.io` | `127.0.0.1:8001` |

*(If ports `3001` or `8001` are already used on your VPS, override `FRONTEND_HOST_PORT` / `BACKEND_HOST_PORT` in `.env.prod`.)*

---

## 1. Add 2 DNS A records (at your DNS provider for `asterisk-eg.io`)
Point both to your VPS IP address:
- `A`  `basari` → `<YOUR_VPS_IP>`
- `A`  `api.basari` → `<YOUR_VPS_IP>`

## 2. Update Supabase (takes 30 seconds)
1. **SQL Editor** → run [`supabase/migrations/0002_add_openai_provider.sql`](../../supabase/migrations/0002_add_openai_provider.sql) *(safe upgrade for projects that already ran `0001_initial_schema.sql`)*.
2. **Authentication → URL Configuration**:
   - **Site URL:** `https://basari.asterisk-eg.io`
   - **Redirect URLs:** `https://basari.asterisk-eg.io/auth`

## 3. Clone & configure `.env.prod` on your VPS
```bash
sudo mkdir -p /opt/basari-ai
sudo chown $USER:$USER /opt/basari-ai
git clone https://github.com/arahman25/basariai.git /opt/basari-ai
cd /opt/basari-ai
cp .env.example .env.prod
nano .env.prod
```

Fill in these values in `.env.prod` (never commit `.env.prod`!):
```env
# Public (browser-safe)
NEXT_PUBLIC_API_BASE_URL=https://api.basari.asterisk-eg.io
NEXT_PUBLIC_SUPABASE_URL=https://<YOUR_PROJECT_REF>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=<YOUR_ANON_KEY>

# Server-side only (SECRET — backend only!)
APP_ENV=production
CORS_ALLOWED_ORIGINS=https://basari.asterisk-eg.io
SUPABASE_URL=https://<YOUR_PROJECT_REF>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<YOUR_SERVICE_ROLE_KEY>
SUPABASE_JWT_AUDIENCE=authenticated
DEFAULT_AI_PROVIDER=openai
DEFAULT_OPENAI_MODEL=gpt-4o-mini
ALLOWED_OPENAI_MODELS=gpt-4o-mini,gpt-4.1-mini,gpt-4o
DEFAULT_GEMINI_MODEL=gemini-3.5-flash
ALLOWED_GEMINI_MODELS=gemini-3.5-flash,gemini-3.8-flash,gemini-3.5-flash-lite
DEV_ALLOW_IN_MEMORY=false

# Localhost ports on VPS
FRONTEND_HOST_PORT=3001
BACKEND_HOST_PORT=8001
```

## 4. Start both containers
```bash
docker compose -f infrastructure/vps/docker-compose.prod.yml --env-file .env.prod up -d --build
```
Verify locally on the VPS:
```bash
curl http://127.0.0.1:8001/health
curl http://127.0.0.1:8001/ready
curl http://127.0.0.1:3001/api/health
```

## 5. Automatic HTTPS via Coolify / Traefik v3.8
Your VPS runs `coolify-proxy` (Traefik v3.8) on the `coolify` Docker network with `letsencrypt` automatic SSL. The Traefik labels inside `infrastructure/vps/docker-compose.prod.yml` automatically route:
- `https://basari.asterisk-eg.io` → `frontend:3000` (with HTTP→HTTPS redirect)
- `https://api.basari.asterisk-eg.io` → `backend:8000` (with HTTP→HTTPS redirect)

No Nginx or manual `certbot` setup is needed.

## 6. Post-launch smoke test
1. `https://api.basari.asterisk-eg.io/health` → `{"status":"ok"}`
2. `https://api.basari.asterisk-eg.io/ready` → `{"status":"ready"}`
3. `https://basari.asterisk-eg.io/api/health` → `{"status":"ok"}`
4. `https://api.basari.asterisk-eg.io/docs` → `404` (disabled in production)
5. Open `https://basari.asterisk-eg.io/auth` and create your account.
6. Promote yourself to Super Admin in Supabase SQL Editor:
   ```sql
   update public.profiles set role = 'super_admin' where id = '<YOUR_USER_UUID>';
   ```
7. Go to **Settings** → paste your **OpenAI API key** (`sk-...`) → click **Validate & save key** (only `••••last4` displays!).
   *(Note: consumer ChatGPT Go / Gemini Pro web subscriptions do not include API keys. Use your OpenAI API key, or a free-tier Google AI Studio Gemini API key.)*
8. Create a brand kit in **Brands**, generate Instagram captions & hashtags in **Generate**, edit & save, confirm it appears in **History**.

## 7. Updating later (takes 1 command!)
```bash
cd /opt/basari-ai
git pull
docker compose -f infrastructure/vps/docker-compose.prod.yml --env-file .env.prod up -d --build
```
