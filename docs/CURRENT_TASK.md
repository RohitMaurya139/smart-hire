# Current Task — SmartHire

> **Last Updated:** 2026-12-27
> **Active Branch:** `master` (HEAD `24dffa1`; packaging + EC2/Vercel deploy config + handover docs ready to commit)
> **Database Head:** **`d1e2f3a4b5c6 (head)`** (5 linear Alembic migrations)

---

## Last Completed Milestone
**Backend Packaging Fixes & Vercel + AWS EC2 Free Tier Deployment Config (`ADR-021`)** (following Phases 0–7 + Custom SMTP `ADR-019`/`ADR-020` in `24dffa1`):
- Fixed `backend/pyproject.toml` (`[build-system]`, `packages.find = ["app*"]`, runtime `httpx`) and `backend/requirements.txt` (added missing `langgraph`).
- Added root `.dockerignore`, updated `backend/Dockerfile` (`--proxy-headers`), and created `docker-compose.prod.yml`, `Caddyfile`, and `frontend/vercel.json`.
- Expanded `docs/DEPLOYMENT_GUIDE.md` with the exact AWS EC2 Free Tier + Vercel runbook.

## Current Task
**AWS EC2 Free Tier + Vercel Deployment Execution**

## Current Task Status
**Config & Runbook Complete — Waiting on External User Actions (Stop `next dev` for clean build check, commit, then provision EC2 + Vercel)**

## Completed Subtasks
- Restored full project state and re-verified baseline `ruff` + `pytest` (`51/51`, 0 warnings) + `alembic heads`/`history` (`d1e2f3a4b5c6`).
- Identified and fixed two backend packaging bugs (`httpx` in `dev` instead of runtime `dependencies` in `backend/pyproject.toml`; missing `langgraph` in `backend/requirements.txt`; missing `[build-system]`/`packages.find` for `pip install ./backend`).
- Added root `.dockerignore` (fixed missing root context ignore for `backend/Dockerfile`).
- Updated `backend/Dockerfile` with `--proxy-headers` for Caddy TLS termination.
- Added `docker-compose.prod.yml` (private Postgres 16 + FastAPI w/ persistent `smarthire_uploads` volume + Caddy HTTPS; only `80`/`443` exposed; outbound SMTP `587`/`465` open).
- Added `Caddyfile` (`max_size 100MB`) and `frontend/vercel.json` (Next.js + baseline security headers).
- Rewrote `docs/DEPLOYMENT_GUIDE.md` with the step-by-step Vercel + AWS EC2 Free Tier runbook (`$1` AWS Budgets alert, Security Group, `2 GB` swapfile, secret generation, backups, verification checklist).
- Verified `docker compose -f docker-compose.prod.yml config --quiet` (exit `0`), `vercel.json`/`pyproject.toml`/`requirements.txt` sanity check, `ruff` (`0` errors), `test_phase6_hardening.py` (`5/5`), and `tsc --noEmit` (`0` errors).
- Updated `docs/{PROJECT_PROGRESS,CURRENT_TASK,CHANGELOG,DECISIONS}.md` and logged `docs/session-logs/021-ec2-vercel-deploy-prep.md`.

## Incomplete Subtasks / External Actions Remaining
- **Clean Next.js production build:** Blocked inside this session because an external `next dev` process actively rewrote `frontend/.next/` during `Collecting page data` (`Invariant: no direct app page entry found for /_not-found`). Stop `next dev` and run `pnpm.cmd --dir frontend run build` (`24` routes expected).
- **Commit changes & push to GitHub** (user authorization required before commit/push).
- **Live cloud provisioning (user account actions):** Launch AWS EC2 Free Tier + `$1` billing alert + Elastic IP + DNS `A` record, create server-only `.env`, boot `docker compose -f docker-compose.prod.yml up -d --build`, import `frontend/` on Vercel with `NEXT_PUBLIC_API_BASE_URL`, update Google Cloud OAuth callback URI, and test Custom SMTP end-to-end.
- **Deferred backlog (`docs/TODO.md`):** Duplicate candidate detection (manual review), Playwright E2E, `HttpOnly` cookie + CSRF, Cloudflare R2 object storage, online dependency audit, untracking 7 legacy synthetic `.docx` files under `storage/`, inspecting Next.js dev overlay `"1 Issue"` badge.

## Files Created or Modified (This Session)
- **Modified:** `backend/pyproject.toml`, `backend/requirements.txt`, `backend/Dockerfile`, `docs/DEPLOYMENT_GUIDE.md`, `docs/PROJECT_PROGRESS.md`, `docs/CURRENT_TASK.md`, `docs/CHANGELOG.md`, `docs/DECISIONS.md` (`ADR-021`).
- **Created:** `.dockerignore`, `docker-compose.prod.yml`, `Caddyfile`, `frontend/vercel.json`, `docs/session-logs/021-ec2-vercel-deploy-prep.md`.
- *(Also still uncommitted from prior handover: `docs/{API_DOCUMENTATION,DATABASE_SCHEMA,SECURITY_PRIVACY}.md`, `docs/session-logs/020-smtp-rbac-handover.md`.)*

## Tests Performed (Actual Results)
| Check | Command | Result |
|---|---|---|
| Full backend pytest suite (baseline before packaging edits) | `backend\.venv\Scripts\pytest.exe backend -v` | **PASS** — **51 passed in 46.84s** (0 warnings) |
| Ruff lint | `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts` | **PASS** — `All checks passed!` (`0` errors) |
| Hardening & Alembic round-trip pytest | `backend\.venv\Scripts\pytest.exe backend/tests/test_phase6_hardening.py -v` | **PASS** — **5 passed in 19.47s** (0 warnings) |
| Production Compose schema validation | `docker compose -f docker-compose.prod.yml config --quiet` (dummy env vars) | **PASS** — `compose_exit=0` |
| Packaging & JSON validation | Python `tomllib`/`json` check on `pyproject.toml`, `requirements.txt`, `vercel.json` | **PASS** — `httpx`, `langgraph`, `build-system`, `packages.find`, `vercel.json` verified |
| Frontend TypeScript strict check | `pnpm.cmd --dir frontend run typecheck` | **PASS** — `0` errors |
| Alembic head & history | `Set-Location backend; .venv\Scripts\alembic.exe heads; history --verbose` | **PASS** — `d1e2f3a4b5c6 (head)` |
| Frontend production build | `pnpm.cmd --dir frontend run build` (twice, including after deleting `.next`) | **BLOCKED** — external `next dev` rewrote `frontend/.next/` mid-build (`Invariant: no direct app page entry found for /_not-found`); compilation (51s) & lint/typecheck passed |

## Exact Next Action
1. Stop your running `next dev` terminal and run:
   ```powershell
   Remove-Item -Recurse -Force frontend\.next
   pnpm.cmd --dir frontend run build
   ```
   Confirm `24` routes build cleanly.
2. Optionally inspect/untrack the 7 legacy synthetic `.docx` files under `storage/` (`git rm -r --cached storage/`), then review, commit, and push the deployment prep changes.
3. Follow [docs/DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) Section 3 to launch AWS EC2 Free Tier + Caddy HTTPS (`docker-compose.prod.yml`) and connect Vercel (`frontend/`).
