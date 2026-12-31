# Troubleshooting

## Node.js / pnpm
- **`node` or `pnpm` not recognized on Windows:** Install Node.js 20 LTS (`winget install --id OpenJS.NodeJS.20 -e --source winget`), enable Corepack (`corepack enable`), then close and reopen your terminal so `PATH` reloads.
- **`pnpm.ps1 cannot be loaded because running scripts is disabled` on Windows PowerShell:** Run `pnpm.cmd` instead of `pnpm`, or run from a shell whose execution policy allows signed local scripts.
- **Standalone build `EPERM: operation not permitted, symlink` on Windows:** Next.js `output: "standalone"` replicates pnpm symlinks, which requires Windows Developer Mode or elevated privileges. By default, `frontend/next.config.mjs` enables standalone output when `NEXT_OUTPUT_STANDALONE=1` (set automatically in `frontend/Dockerfile` and CI on Linux).
- **`frozen-lockfile` fails:** Ensure you run `pnpm install --frozen-lockfile` with the pinned pnpm version declared in `frontend/package.json` (`packageManager`).
- **Next.js build warns about missing `NEXT_PUBLIC_API_BASE_URL`:** Feature 001 provides a safe default (`http://localhost:8000`) in local `.env.example`; verify `frontend/.env.local` exists if overriding.

## Python / uv
- **`uv` not found:** Install via `winget install --id=astral-sh.uv -e` and reopen your terminal.
- **Wrong Python version:** Run `uv python install 3.11` and then `uv sync --locked` inside `backend/`.
- **Microsoft Store `python.exe` access errors on Windows:** Use `uv run ...` rather than calling the WindowsApps `python.exe` shim directly.
- **`uv sync --locked` fails after editing `pyproject.toml`:** Regenerate the lockfile with `uv lock` and review the diff before committing.

## Docker / Compose
- **`docker` not recognized or daemon not running:** Install and start Docker Desktop (ensure WSL 2 backend is enabled on Windows), then retry `docker --version` and `docker info`.
- **Port `3000` or `8000` already in use:** Override `FRONTEND_PORT` or `BACKEND_PORT` in your local `.env` file or stop the conflicting process.
- **Frontend container cannot reach `http://localhost:8000`:** Inside a container, `localhost` refers to that container itself. Use `INTERNAL_API_BASE_URL=http://backend:8000` for server-side container-to-container calls; keep `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` for browser calls.
- **Stale image after dependency change:** Rebuild explicitly with `docker compose up --build` or `docker build --no-cache`.

## Git
- **`src refspec main does not match any`:** Make at least one commit before running `git push -u origin main`.
- **Line-ending warnings (CRLF/LF on Windows):** Follow `.editorconfig`; Git handles normalization automatically when configured appropriately.
