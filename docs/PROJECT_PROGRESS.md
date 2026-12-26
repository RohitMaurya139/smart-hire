# Project Progress — SmartHire

> **Last Updated:** 2026-12-27
> **Current Phase:** Phase 0, Phase 1, Multi-LLM Router & Phase 1.5 (Public Landing + Design System + Google OAuth + Onboarding) — Complete & Verified
> **Overall Status:** Full-stack foundation with premium public landing page, real Google OAuth 2.0 flow, first-time workspace onboarding, centralized multi-LLM router, and tenant-isolated ATS dashboard verified locally.

---

## Completed Milestones

- **Workspace & Runtime Audit (2026-12-27):**
  - Confirmed repo was newly initialized (`master` branch, zero commits) containing only `HireFlow_AI_PROJECT_CONTEXT.md`.
  - Preserved `HireFlow_AI_PROJECT_CONTEXT.md` untouched and copied it to canonical `PROJECT_CONTEXT.md`.
  - Detected available runtimes: `Python 3.12.6`, `uv 0.14.0`, `Node v24.11.1`, `npm.cmd 11.6.2`, `pnpm.cmd 10.17.1`, `Docker 29.6.2`.
- **Permanent Memory System (2026-12-27):**
  - Created `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`.
- **Architecture & Spec Documentation (2026-12-27):**
  - Created `docs/PRD.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md` (with Mermaid ER diagram), `docs/API_DOCUMENTATION.md`, `docs/AI_AGENT_DESIGN.md`, `docs/SECURITY_PRIVACY.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_PROGRESS.md`, `docs/DECISIONS.md`.
- **Phase 0/1 Foundation Implementation (2026-12-27):**
  - Root configs: `.gitignore`, `.env.example`, `docker-compose.yml`, `README.md`.
  - `ai_engine/` provider-agnostic package (`BaseLLMProvider`, `MockLLMProvider`, `get_llm_provider` factory).
  - `backend/` FastAPI modular monolith:
    - Core config, bcrypt + PyJWT security, logging, structured error handlers.
    - SQLAlchemy 2.x models (10 Phase 1 entities, zero protected-trait columns, mandatory `organization_id`).
    - Alembic configuration (`alembic.ini`, `alembic/env.py`, `alembic/script.py.mako`).
    - Tenant-scoped repositories & domain services with RBAC (`owner`, `admin`, `recruiter`, `interviewer`) and last-owner protection.
    - REST routes under `/api/v1`: `/health`, `/auth`, `/organizations`, `/members`, `/jobs`, `/public/jobs`, `/candidates`, `/applications`, `/analytics/overview`, `/audit/logs`.
  - `scripts/seed_dev.py` with strictly synthetic Indian SMB workspace (`Kaveri Tech Solutions`).
  - `frontend/` Next.js 15 App Router + React 19 + TypeScript strict + Tailwind CSS:
    - Public pages: `/`, `/jobs`, `/login`, `/register`.
    - Authenticated workspace shell (`AppShell`) with real backend integration: `/dashboard`, `/dashboard/jobs`, `/dashboard/candidates`, `/dashboard/applications`, `/dashboard/analytics`, `/dashboard/team`, `/dashboard/settings`.
    - Clean roadmap views for upcoming phases: `/dashboard/resumes` (P2), `/dashboard/interviews` (P3–4), `/dashboard/assistant` (P3).

- **Centralized Multi-LLM Architecture (2026-12-27):**
  - Verified live free-tier limits, structured-output support, and data-privacy terms for Google Gemini, Groq, and NVIDIA NIM (`build.nvidia.com`).
  - Implemented `ai_engine/config.py`, `ai_engine/providers/{base,mock,openai_compat,gemini,groq,nvidia,registry,factory}.py`, and `ai_engine/router.py` (`LLMRouter` with per-task routing, `Retry-After` backoff, quota-vs-rate-limit classification, explicit fallback chains, and extensible provider registry).
  - Wired backend `backend/app/core/config.py`, `backend/app/services/ai_service.py` (sanitized `ai_runs` persistence hook), `backend/app/api/v1/ai.py` (`GET /api/v1/ai/providers` & `GET /api/v1/ai/runs`), `/health` reporting, and updated `.env.example`.

- **Phase 1.5 — Public Landing Page, Design System & Google OAuth (2026-12-27):**
  - Updated `PROJECT_CONTEXT.md` (Section 18), `GEMINI.md`, `AGENTS.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/API_DOCUMENTATION.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/DECISIONS.md` (`ADR-011`, `ADR-012`), and `.env.example`.
  - Created `docs/agents/UI_UX_AGENT.md`, `docs/DESIGN_SYSTEM.md`, and `docs/GOOGLE_OAUTH_SETUP.md`.
  - Implemented backend Google OAuth 2.0 Authorization Code flow (`app/services/google_oauth_service.py`, HMAC-signed CSRF `state`, `email_verified` enforcement, nullable `password_hash`, `auth_provider`, `google_sub`, `avatar_url`, `/auth/config`, `/auth/google/start`, `/auth/google/callback`, `/auth/onboarding/*`).
  - Added `framer-motion` (`MotionRoot` with `reducedMotion="user"`) + reusable `BrandLogo`, `ProductPreview` (interactive 3-tab preview using synthetic data), `MarketingNavbar`, `FaqAccordion`, and `MarketingFooter`.
  - Rebuilt `/` as the full 11-section premium public landing page with zero fabricated logos/testimonials/metrics; added `/privacy`, `/terms`, `/auth/callback`, and `/onboarding`.
  - Upgraded `/login` & `/register` with real **Continue with Google** button + returning-user redirect to `/dashboard`, and upgraded `AppShell` with Quick Actions menu, real audit-backed Notifications popover, User Profile menu, and Logout → `/`.

- **SmartHire Official Brand Identity & Design System Upgrade (2026-12-27):**
  - Created 7 original geometric **SH monogram** vector SVGs in `frontend/public/brand/` (`smarthire-logo.svg`, `smarthire-logo-light.svg`, `smarthire-logo-dark.svg`, `smarthire-logo-mono.svg`, `smarthire-symbol.svg`, `smarthire-icon.svg`, `smarthire-favicon.svg`) with restrained Antique Brass accent (`#B79A62`).
  - Applied exact official palette across `tailwind.config.ts`, `globals.css`, `layout.tsx`, `BrandLogo`, `primitives.tsx` (status badges always paired with text labels — never color alone), Deep Evergreen sidebar `AppShell`, landing page (`/`), auth/onboarding, `/jobs`, `/privacy`, and `/terms`.
  - Updated `backend/app/core/config.py` (`app_name="SmartHire"`), `.env.example`, `PROJECT_CONTEXT.md` (Section 19), `docs/DESIGN_SYSTEM.md`, `docs/agents/UI_UX_AGENT.md`, and `docs/DECISIONS.md` (`ADR-013`).

- **Pre-Phase 2 Hygiene (2026-12-27):**
  - Upgraded `next` from `15.5.0` → `15.5.31` (cleared `CVE-2025-66478` deprecation notice).
  - Verified zero `.env` files / secret patterns, all 18 backend tests, ruff, frontend typecheck, and 21/21 static route build.
  - Confirmed baseline commit `d437472` on `master`; committed hygiene changes (`next@15.5.31` + memory logs including `docs/session-logs/003-pre-phase2-hygiene.md`).

## Currently Being Developed

- None actively executing — pre-Phase 2 hygiene complete. Ready to begin **Phase 2: Resume Intelligence**. See [`CURRENT_TASK.md`](./CURRENT_TASK.md).

## Pending Tasks

- **Database verification:** Generate initial Alembic migration (`alembic revision --autogenerate`) and verify against live PostgreSQL 16 via Docker Compose (`docker compose up -d postgres`).
- **Phase 2 (Resume Intelligence):** PDF/DOCX upload & safe validation, local text extraction (`pypdf` / `python-docx`), live free-tier LLM adapters (`gemini`, `groq`, `nvidia`), LangGraph resume parsing, explainable job-relevance matching, public apply form with consent capture.
- **Phase 3 (AI Recruitment):** Interview question generation & rubrics, candidate comparison, AI recruiter assistant with read-only tools first & human confirmation, AI analytics narrative reports.
- **Phase 4 (Recruitment Automation):** Drag-and-drop Kanban pipeline, interview scheduling, human-approved communication drafts.
- **Phase 5 (Analytics & SaaS):** Recharts visualizations, invitation acceptance, CSV export, onboarding module.
- **Phase 6 (Hardening & Deployment):** Playwright E2E, `HttpOnly` cookie/CSRF hardening, rate limiting, ₹0 cloud deployment evaluation.

## Known Issues / Environment Notes

- `email-validator` enforces RFC 6761 and rejects `.local` / `.invalid` synthetic domains; all tests and `scripts/seed_dev.py` use RFC 2606 `example.com` addresses instead.
- `fastapi.testclient` emits a `StarletteDeprecationWarning` regarding `httpx` vs `httpx2` (non-blocking, tests pass).
- No local `psql` CLI installed; Docker Desktop (`29.6.2`) is installed for PostgreSQL 16. Local smoke runs default to SQLite when `DATABASE_URL` is omitted.
- PowerShell execution policy blocks `.ps1` shims for `npm`/`pnpm`; use `npm.cmd`/`pnpm.cmd`.
- Automated checks not yet executed: PostgreSQL live migration check (Docker daemon not started in sandbox) and Playwright browser E2E tests.

## Tests Completed

| Check | Command | Result |
|---|---|---|
| Backend unit, API, RBAC, tenant isolation, multi-LLM & OAuth tests | `backend\.venv\Scripts\pytest.exe backend -v` | **PASS** — 18 passed, 1 warning in 6.86s |
| Python lint & formatting | `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts` | **PASS** — All checks passed (0 errors) |
| Synthetic DB seed (updated schema) | `backend\.venv\Scripts\python.exe scripts\seed_dev.py` | **PASS** — Seeded `Kaveri Tech Solutions` (3 jobs, 5 candidates, 1 org) |
| Frontend TypeScript strict check | `pnpm.cmd --dir frontend run typecheck` | **PASS** — 0 errors |
| Frontend production build | `pnpm.cmd --dir frontend run build` | **PASS** — 21/21 routes built cleanly (Next.js 15.5.31) |
| Secret & `.env` hygiene scan | PowerShell recursive regex + filename scan | **PASS** — 0 stray `.env` files, 0 secret matches |

## Next Implementation Milestone

Start **Phase 2: Resume Intelligence** — storage abstraction, secure PDF/DOCX validation, local text extraction, DB migration for resume/matching tables, LangGraph parsing & explainable matching via `create_ai_router()`, public job apply form with consent, and `/dashboard/resumes` UI.

## Recently Modified Files

- Root: `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `README.md`, `.gitignore`, `.env.example`, `docker-compose.yml`
- Docs: `docs/PRD.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md`, `docs/API_DOCUMENTATION.md`, `docs/AI_AGENT_DESIGN.md`, `docs/SECURITY_PRIVACY.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_PROGRESS.md`, `docs/DECISIONS.md`, `docs/DESIGN_SYSTEM.md`, `docs/GOOGLE_OAUTH_SETUP.md`, `docs/CURRENT_TASK.md`, `docs/CHANGELOG.md`, `docs/agents/UI_UX_AGENT.md`, `docs/session-logs/001-foundation-multi-llm-smarthire.md`
- AI Engine: `ai_engine/{__init__,config,router}.py`, `ai_engine/providers/{__init__,base,mock,openai_compat,gemini,groq,nvidia,registry,factory}.py`
- Backend: `backend/{pyproject.toml,requirements.txt,alembic.ini}`, `backend/alembic/{env.py,script.py.mako}`, `backend/app/services/{ai_service,google_oauth_service,...}.py`, `backend/app/api/v1/{ai,auth,...}.py`, `backend/tests/{conftest,test_auth_and_isolation,test_jobs_candidates_pipeline,test_ai_provider,test_google_oauth}.py`
- Scripts: `scripts/seed_dev.py`
- Frontend: `frontend/public/brand/*.svg`, `frontend/{package.json,tsconfig.json,next.config.mjs,postcss.config.mjs,tailwind.config.ts}`, `frontend/{app,components,features,lib,types}/...`
