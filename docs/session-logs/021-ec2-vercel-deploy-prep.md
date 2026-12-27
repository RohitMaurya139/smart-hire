# Session Log 021 — Packaging Fixes & Vercel + AWS EC2 Free Tier Deployment Prep

- **Date:** 2026-12-27
- **Branch:** `master` (HEAD `24dffa1`)
- **Alembic Head:** `d1e2f3a4b5c6 (head)` (linear 5-migration chain)

---

## Summary of Work Performed
1. **State Recovery & Verification:** Read all memory docs (`GEMINI.md`, `AGENTS.md`, `PROJECT_CONTEXT.md`, `PROJECT_PROGRESS.md`, `CURRENT_TASK.md`, `DEVELOPMENT_ROADMAP.md`, `DECISIONS.md`, `DEPLOYMENT_GUIDE.md`, `TODO.md`, `020-smtp-rbac-handover.md`), inspected Git state, repo layout, Dockerfiles, Compose, packaging configs, and Alembic history. Verified baseline `ruff` (`0` errors), full `pytest` (`51 passed in 46.84s`, `0` warnings), and tracked `.env` check (only `.env.example`).
2. **Discovered & Fixed Real Packaging / Docker Bugs:**
   - `backend/pyproject.toml`: moved `httpx>=0.27.0,<1.0.0` from optional `dev` deps into runtime `dependencies` (used by `google_oauth_service.py`, `ai_engine/embeddings.py`, and all 4 live LLM providers); added `[build-system]` (`setuptools>=69.0`) and `[tool.setuptools.packages.find] include = ["app*"]` so `pip install ./backend` doesn't collide on `app` vs `alembic`.
   - `backend/requirements.txt`: added missing `langgraph>=0.2.0,<2.0.0`.
   - Added root `.dockerignore` (previously only `backend/.dockerignore` existed, which Docker ignores when `context: .` is used from the monorepo root).
3. **Vercel + AWS EC2 Free Tier Deployment Stack (`ADR-021`):**
   - Updated `backend/Dockerfile` (`--proxy-headers` for Caddy TLS termination).
   - Created `docker-compose.prod.yml` (private `postgres:16-alpine` + `backend` with persistent `smarthire_uploads` volume + `caddy:2-alpine` publishing only `80`/`443` while keeping outbound SMTP `587`/`465` open).
   - Created `Caddyfile` (automatic Let's Encrypt HTTPS + `request_body max_size 100MB` for bulk uploads).
   - Created `frontend/vercel.json` (Next.js preset + baseline security headers).
   - Updated `docs/DEPLOYMENT_GUIDE.md` with the complete EC2 + Vercel runbook (`$1` AWS Budgets alert, Security Group, `2 GB` swapfile, secret generation, backups, post-deploy verification checklist).

## Test Results
- `backend\.venv\Scripts\pytest.exe backend -v` (baseline): **PASS — 51 passed in 46.84s** (`0` warnings)
- `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts`: **PASS — All checks passed!**
- `backend\.venv\Scripts\pytest.exe backend/tests/test_phase6_hardening.py -v`: **PASS — 5 passed in 19.47s** (`0` warnings)
- `docker compose -f docker-compose.prod.yml config --quiet` (dummy env vars): **PASS — `compose_exit=0`**
- Python `tomllib`/`json` validation (`pyproject.toml`, `requirements.txt`, `vercel.json`): **PASS**
- `pnpm.cmd --dir frontend run typecheck`: **PASS — 0 errors**
- `pnpm.cmd --dir frontend run build`: **BLOCKED** — external `next dev` process actively rewrote `frontend/.next/` 20s after `next build` exited (`Invariant: no direct app page entry found for /_not-found`). Compilation (51s) and lint/typecheck passed.

## Blockers / Remaining Items
- Stop the running `next dev` terminal and re-run `pnpm.cmd --dir frontend run build` (`24` routes expected) before deploying.
- Cloud provisioning (`AWS EC2 Free Tier` + `Vercel` + DNS + server-only `.env`) awaits user account execution.
- Note: 7 legacy synthetic `.docx` files remain tracked under `storage/` from pre-`.gitignore` commits; Next.js dev overlay `"1 Issue"` badge still uninspected.

## Next Steps
1. Stop `next dev`, clear `frontend/.next`, and verify `pnpm.cmd --dir frontend run build`.
2. Review, commit, and push deployment prep + handover docs.
3. Follow `docs/DEPLOYMENT_GUIDE.md` Section 3 to deploy backend + Postgres + Caddy on AWS EC2 Free Tier and frontend on Vercel.
