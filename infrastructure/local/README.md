# Local Orchestration Conventions

Local multi-service orchestration lives in the root `docker-compose.yml`.

- Starts `frontend` (`:3000`) and `backend` (`:8000`) without requiring Supabase.
- Container-to-container server calls use Docker service DNS (`http://backend:8000`).
- Browser-side calls use host-reachable URLs (`http://localhost:8000`).
- Local overrides belong in an untracked `.env` or `docker-compose.override.yml`.
