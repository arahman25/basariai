# Basari AI Frontend

Next.js 14.x (App Router + TypeScript) foundation application for Basari AI (Feature 001).

## Routes
- `/` — minimal foundation status page.
- `/api/health` — non-sensitive container health probe returning `{"status": "ok"}`.

## Local development (with `pnpm`)
```bash
pnpm install --frozen-lockfile
pnpm dev
```

## Checks
```bash
pnpm lint
pnpm typecheck
pnpm build
```
