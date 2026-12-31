# Project Progress — SmartHire

> **Last Updated:** 2026-12-31
> **Current Phase:** **LIVE IN PRODUCTION + Soft Forest Neumorphism UI Redesign Complete**
> **Overall Status:** Phases 0–7, encrypted per-workspace Custom SMTP (`ADR-019`/`ADR-020`), deployment hardening (`ADR-021`), live production deployment (Vercel + AWS EC2 + PostgreSQL 16 + Caddy HTTPS), hygiene/doc sync (session 023), and the complete **Soft Forest Neumorphism Light/Dark UI redesign** (`ADR-022`, session 024) are complete! Verified locally on 2026-12-31: `51/51` `pytest` (unchanged backend), `0` `ruff` errors, `0` TS errors, and `24/24` Next.js 15.5.31 static routes (`17.4s`).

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

- **Official SmartHire Logo Integration (2026-12-27):**
  - Read `SmartHire-logo/README.md` and copied `smarthire-primary.png` (`2207×758` transparent PNG) to `frontend/public/logo/smarthire-primary.png` (preserving original `SmartHire-logo/`).
  - Added `<BrandLogo variant="lockup" />` (`object-contain`) and wired across `MarketingNavbar`, `MarketingFooter` (Warm Ivory plate), `/login`, `/register`, `/onboarding`, and `/jobs`, keeping simplified vector SH mark for compact sidebar & favicon.

- **Multi-LLM Model Catalog Update & Dynamic Discovery (2026-12-27):**
  - Verified requested Gemini (`gemini-3.8-flash`, `gemini-helium`), Groq (`openai/gpt-oss-20b`, `openai/gpt-oss-120b`), and NVIDIA (`nvidia/nemotron-3.5-lightning-30b-a3b`, `deepseek-ai/deepseek-v4-flash`, `meta/llama-3.3-70b-instruct`) model IDs and pricing/free-tier caveats (`ADR-014`).
  - Added `ai_engine/discovery.py` (TTL-cached `/models`), `AIInvalidModelError` (never substitutes unavailable models), explicit per-task env vars, `GET /api/v1/ai/providers/{provider_name}/models`, and updated `.env.example` & `docs/AI_AGENT_DESIGN.md`.
  - Logged `docs/session-logs/005-multi-llm-models-and-discovery.md`.

- **Phase 2 — Resume Intelligence & Live Account Discovery (2026-12-27):**
  - Verified live `/models` discovery across all 3 configured accounts (zero secrets printed, zero inference tokens): `gemini-helium` (`50` models), `openai/gpt-oss-20b` (`11` models), `nvidia/nemotron-3.5-super-vl-120b-a12b` (`33` models); confirmed `GOOGLE_OAUTH=ENABLED`.
  - Installed `python-multipart`, `pypdf`, `python-docx`.
  - Implemented `ResumeFile`, `CandidateSkill`, `CandidateExperience`, `CandidateEducation`, `MatchingRun`, `MatchingEvidence` models.
  - Implemented `storage_service.py`, `text_extractor.py`, `ai_engine/workflows/{resume_parser,matcher}.py`, `resume_service.py`, `matching_service.py`, `/api/v1/resumes`, `/api/v1/matching`, and `POST /api/v1/public/jobs/{id}/apply`.
  - Built real `/dashboard/resumes` workspace and public **Apply Now** form on `/jobs`; isolated `backend/tests/conftest.py` from live `.env`.
  - Logged `docs/session-logs/006-phase2-resume-intelligence.md`.

- **Centralized Embedding Adapters (`ADR-015`, 2026-12-27):**
  - Integrated `gemini-embedding-001` and `nvidia/nemotron-3.5-embed-8b` (both live-verified `available=True`) + deterministic `mock` default via `ai_engine/embeddings.py` and `GET /api/v1/ai/embeddings`.
  - Fixed `GeminiProvider.list_models()` to follow `nextPageToken` pagination (`pageSize=200`).
  - Logged `docs/session-logs/007-embedding-providers.md`.

- **Phase 3 — AI Recruitment Workflows (2026-12-27):**
  - Added `Interview`, `InterviewQuestion`, and `InterviewFeedback` ORM models + enums.
  - Added `ai_engine/workflows/{interview_prep,job_drafter,recruiter_assistant}.py`.
  - Added `interview_service.py` (with `populate_existing=True` identity-map fix), `assistant_service.py`, `/api/v1/interviews/*`, and `/api/v1/assistant/{chat,draft-job,compare}`.
  - Replaced final roadmap stubs with live `/dashboard/interviews` and `/dashboard/assistant` workspaces.
  - Logged `docs/session-logs/008-phase3-ai-workflows.md`.

- **Phase 4 — Recruitment Automation (2026-12-27):**
  - Added `CommunicationType`, `CommunicationStatus`, and `Communication` ORM model matching `docs/DATABASE_SCHEMA.md`.
  - Added `ai_engine/workflows/comm_drafter.py` routing via `LLMRouter.generate_structured(..., task=AITask.COMMUNICATION_DRAFT)` with deterministic polite mock templates and `placeholders_to_verify`.
  - Added `backend/app/schemas/phase4.py`, `backend/app/repositories/communication_repo.py`, `backend/app/services/communication_service.py` (strict human approval gate, edit-resets-approval, locked post-send, local sandbox/copy logging, tenant isolation, full audit logs), and `backend/app/api/v1/communications.py`.
  - Added `PATCH /api/v1/interviews/{interview_id}` (`InterviewUpdateRequest`) for timezone-safe rescheduling, meeting link updates, status changes, and invite draft refresh.
  - Built `/dashboard/communications` (new `AppShell` sidebar item), upgraded `/dashboard/applications` Kanban with native HTML5 drag-and-drop + human confirmation modal & reason input (retaining dropdown fallback), upgraded `/dashboard/interviews` with `datetime-local` scheduling/rescheduling & quick link to Communications, and added a filterable paginated Organization Activity Timeline to `/dashboard/analytics`.
  - Added `backend/tests/test_phase4_automation.py` (2 comprehensive tests covering approval gate, edit/re-approve reset, cross-tenant isolation, audit trail, and interview rescheduling).
  - Logged `docs/session-logs/009-phase4-recruitment-automation.md`.

- **Phase 5 — Analytics & SaaS Readiness (2026-12-27):**
  - Installed `recharts` (`3.11.3`, MIT, `ADR-016`).
  - Added `GET /api/v1/analytics/detailed` (funnel conversion, avg time-in-stage, time-to-hire, daily applications trend, applications by job, and org-scoped `ai_runs` usage metering — naive/aware UTC normalized for SQLite & PostgreSQL portability).
  - Upgraded `/dashboard/analytics` with interactive Recharts `BarChart`, `AreaChart`, horizontal job `BarChart`, `ai_runs` usage metering card, and preserved paginated Activity Timeline.
  - Added `DELETE /api/v1/members/{member_id}` (soft-deactivate protecting self & last owner), `POST /api/v1/members/{member_id}/reactivate`, and `POST /api/v1/members/invitations/{invite_id}/revoke`; upgraded `/dashboard/team` to SmartHire palette with lifecycle controls.
  - Added advanced candidate filters (`location`, `min_experience`, `max_experience`, `skill`, `consent_only`) and Owner/Admin privacy-safe CSV export (`GET /api/v1/candidates/export`, omits email/phone/resume, neutralizes formula injection, logs `candidates_exported`); upgraded `/dashboard/candidates` to SmartHire palette.
  - Added `OnboardingStatus`, `OnboardingRecord` ORM model, `phase5.py`, `onboarding_service.py`, `/api/v1/onboarding-records`, and `/dashboard/onboarding` (new `AppShell` nav item).
  - Added `backend/tests/test_phase5_analytics_saas.py` (3 comprehensive tests covering analytics/AI usage, member/invite lifecycle & CSV export, onboarding CRUD & isolation).
  - Logged `docs/session-logs/010-phase5-analytics-saas.md`.

- **Phase 6 — Testing, Hardening & Free-Tier Deployment (2026-12-27):**
  - Added `backend/app/core/security_middleware.py` (`SecurityHeadersMiddleware`, zero-Redis `SlidingWindowRateLimiter`, `RateLimitMiddleware`, `validate_production_settings()`).
  - Tightened CORS allowlist in `backend/app/main.py`, added `storage/` to `.gitignore`, and disabled rate limiter only inside `conftest.py` (while testing it explicitly in isolation).
  - Fixed `qualname` bug in `backend/alembic.ini`, hardened `backend/alembic/env.py` (`DATABASE_URL` env override + `%` escaping), generated `backend/alembic/versions/5c16300dae80_initial_schema.py` (21 domain tables), verified SQLite `upgrade head → downgrade base → upgrade head` round-trip, and verified offline PostgreSQL DDL (`22` `CREATE TABLE` statements).
  - Added non-root `backend/Dockerfile`, `frontend/Dockerfile`, `.dockerignore` files, `docker-compose.yml` `full` profile, and `docs/DEPLOYMENT_GUIDE.md` (₹0 free-tier hosting evaluation & pre-commercial checklist).
  - Added `backend/tests/test_phase6_hardening.py` (5 tests: security headers, `429` rate limit, production secret guard, OpenAPI route smoke test, Alembic round-trip).
  - Updated `README.md` to official **SmartHire** branding with Phase 6 run/migration/Docker instructions and recorded `ADR-017`.
  - Logged `docs/session-logs/011-phase6-hardening-deployment.md`.

- **Phase 7 Item #5 — One-Click Real Email Sending (2026-12-27):**
  - Added backend-only SMTP settings to `config.py` and `.env.example` (`EMAIL_BACKEND=sandbox` default), `sent`/`failed` statuses, `communications.delivery_error` (Alembic migration `c9d0e1f2a3b4` applied live on PostgreSQL 16.16!).
  - Created `backend/app/services/email_service.py` (stdlib `smtplib` + `EmailMessage`, zero paid SDKs, sanitized error summaries).
  - Added `GET /api/v1/communications/email-config` and `POST /api/v1/communications/{comm_id}/send` (strict `409` human approval gate).
  - Upgraded `/dashboard/communications` with live SMTP/Sandbox banner, 1-click Send button, and inline delivery error alert.
  - Added `backend/tests/test_phase7_email_sending.py` and logged `docs/session-logs/016-phase7-smtp-email-sending.md`.

- **Phase 7 Item #4 — Semantic Talent Rediscovery (2026-12-27):**
  - Added portable `embedding_vector` / `embedding_model` columns to `Job` & `Candidate` + Alembic migration `b8c9d0e1f2a3_add_embedding_columns.py` (applied live on PostgreSQL 16.16!).
  - Created `TalentRediscoveryService` reusing `ai_engine/embeddings.py` (`mock`, `gemini-embedding-001`, `nvidia/nemotron-3.5-embed-8b`), lazy caching, bias-free PII-minimized embedding text, and transparent `shared_skills`.
  - Mounted `GET /api/v1/jobs/{job_id}/rediscover-candidates` and added **Rediscover Talent** panel + 1-click **Invite to Job** button on `/dashboard/jobs`.
  - Added `backend/tests/test_phase7_rediscovery.py` and logged `docs/session-logs/015-phase7-semantic-rediscovery.md`.

- **Phase 7 Item #3 — Real Multi-Step LangGraph Recruiter Agent (2026-12-27):**
  - Installed `langgraph` (`1.3.6`, MIT) in `backend/.venv` and added to `backend/pyproject.toml` (cleared old `StarletteDeprecationWarning`).
  - Built stateful `StateGraph` in `ai_engine/workflows/agent_graph.py` with guardrail routing, `pipeline_overview`, `search_candidates`, `get_evidence`, `prepare_drafts`, and `synthesize` nodes.
  - Wired allowlisted tenant-scoped `AgentToolbox` callbacks in `AssistantService`, added `agent_steps` + `graph_engine` to `AssistantChatResponse`, rendered live execution trace on `/dashboard/assistant`.
  - Added `backend/tests/test_phase7_langgraph_agent.py` and logged `docs/session-logs/014-phase7-langgraph-agent.md`.

- **Phase 7 Item #2 — Bulk Resume Upload & Triage Queue (2026-12-27):**
  - Added `BulkResumeItemResult`, `BulkUploadResponse`, `BulkTriageService` (`MAX_BULK_FILES=50`, partial failure isolation, auto-parse, auto-link, Autopilot trigger + guaranteed matching, evidence-sorted descending), and `POST /api/v1/resumes/bulk-upload`.
  - Upgraded `/dashboard/resumes` with multi-file drag-and-drop uploader, batch summary badges, and evidence-sorted triage table with 1-click **Shortlist** & **Interview** human approval buttons.
  - Added `backend/tests/test_phase7_bulk_triage.py` and logged `docs/session-logs/013-phase7-bulk-resume-triage.md`.

- **Phase 7 Item #1 — Event-Driven Autopilot Pipeline (2026-12-27):**
  - Added `organizations.autopilot_enabled` + Alembic migration `a7b8c9d0e1f2_add_org_autopilot_enabled.py` (applied live on PostgreSQL 16.16!).
  - Added `backend/app/services/autopilot_service.py` (idempotent, fault-isolated, human-in-the-loop: questions unapproved, emails strictly `draft`).
  - Wired triggers into `ResumeService.public_apply_to_job()` (internal coverage % hidden from public response!), `ApplicationService.create_application()`, and `ApplicationService.update_stage()` (`interview`, `selected`, `shortlisted`, `rejected`).
  - Added Autopilot summary toast in `/dashboard/applications` and toggle in `/dashboard/settings`.
  - Added `backend/tests/test_phase7_autopilot.py` and logged `docs/session-logs/012-phase7-autopilot-pipeline.md`.

- **Session Close Polish, Guides & Handover (2026-12-27):**
  - Added `docs/SMTP_SETUP_GUIDE.md` (linked from `README.md`), fixed `.env.example` Docker Postgres credentials (`hireflow` / `hireflow_dev_password` / `hireflow_ai`), added **Built by Rohit Maurya** portfolio link (`https://rm-portfolio-zeta.vercel.app/`) to both footers, removed generic hero eyebrow pill from `frontend/app/page.tsx`, and fixed transparent navbar (`bg-[#F5F1E8]/92` → solid `bg-white` in `navbar.tsx` & `app-shell.tsx`).
  - Logged handover report in `docs/session-logs/017-session-close-handover.md` and recorded `ADR-018`.

- **Owner/Admin-Only Custom SMTP RBAC Hardening & Session Close (`ADR-020`, 2026-12-27):**
  - Added `OrganizationSummary.for_role(org, role)` (`backend/app/schemas/auth.py`) and wired it into `/organizations/current` (`GET`/`PATCH`) and `AuthService.build_context()` (`/auth/me`, `/auth/login`, `/auth/register`, Google OAuth) so `recruiter` and `interviewer` cannot read `custom_smtp_host`, `custom_smtp_username`, `custom_smtp_from_email`, or `custom_smtp_password_set`.
  - Hid Custom SMTP inputs completely for non-admins on `/dashboard/settings`, replacing them with an explicit Owner/Admin restriction notice.
  - Added `test_custom_smtp_restricted_to_owner_and_admin_only` in `backend/tests/test_phase7_email_sending.py` (verifies `admin` access, `recruiter`/`interviewer` `403` on writes & test emails, redacted reads, and untouched SMTP host).
  - Live Gmail SMTP delivery verified visually by user (`SmartHire <maurya0012rohit@gmail.com>` received in inbox); `5` published job openings created in `Newgen Technology pvt. ltd`.
  - Researched deployment hosts (`docs/DEPLOYMENT_GUIDE.md`): confirmed **Render Free blocks outbound SMTP ports `465`/`587`**; recommended **Vercel + AWS EC2 Free Tier** for full Custom SMTP + persistent uploads, or **Vercel + Render Free + Neon Free** (sandbox/HTTPS API) for fast demo.
  - All code committed in `24dffa1` on `master`; synced `docs/{API_DOCUMENTATION,DATABASE_SCHEMA,SECURITY_PRIVACY,DEPLOYMENT_GUIDE,DECISIONS,PROJECT_PROGRESS,CURRENT_TASK,CHANGELOG}.md` and logged `docs/session-logs/020-smtp-rbac-handover.md`.

- **Packaging Fixes & Vercel + AWS EC2 Deployment Prep (`ADR-021`, 2026-12-27):**
  - Fixed `backend/pyproject.toml`: added `[build-system]` (`setuptools>=69.0`), `[tool.setuptools.packages.find] include = ["app*"]` (prevents Docker flat-layout collision between `app` and `alembic`), and moved `httpx>=0.27.0,<1.0.0` from `dev` optional deps to runtime `dependencies`.
  - Fixed `backend/requirements.txt`: added missing `langgraph>=0.2.0,<2.0.0`.
  - Added root `.dockerignore` (excludes `.env`, `.env.*`, `.git`, `frontend/`, `.venv`, local DBs, and `storage/` from the monorepo Docker build context).
  - Updated `backend/Dockerfile` (`--proxy-headers` for Caddy TLS termination) and added `docker-compose.prod.yml` (private Postgres 16 + FastAPI w/ persistent `smarthire_uploads` volume + Caddy automatic HTTPS; only `80`/`443` exposed, outbound SMTP `587`/`465` open).
  - Added `Caddyfile` (`max_size 100MB` for bulk resume batches) and `frontend/vercel.json` (Next.js preset + baseline security headers).
  - Updated `docs/DEPLOYMENT_GUIDE.md` with the complete step-by-step Vercel + AWS EC2 Free Tier runbook (`$1` billing alert, Security Group, `2 GB` swapfile, secret generation, backups, checklist).
  - Logged `docs/session-logs/021-ec2-vercel-deploy-prep.md`.

- **Live Production Deployment — Vercel + AWS EC2 Free Tier (`2026-12-27`):**
  - Verified clean Next.js 15.5.31 production build (`24/24` static routes, `18.2s`), committed & pushed `d6c2f48` to `origin/master`.
  - Created AWS Budgets **`My Zero-Spend Budget` (`$1.00`)** in `ap-south-1` (Mumbai).
  - Launched **`smarthire-api`** (`t3.micro`, Ubuntu `26.04.1 LTS`, `20 GiB gp3`, SSH port `22` locked to user IP, `80`/`443` public), configured `2 GB` swap, Docker `29.10.2`, and Compose `v5.8.1`.
  - Pointed DuckDNS **`smarthire-rohit.duckdns.org`** → `13.204.85.168`.
  - Generated server-only `~/smarthire/.env` (fresh `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, `SMTP_ENCRYPTION_KEY`) and deployed `docker-compose.prod.yml`: private Postgres 16 healthy, Alembic auto-migrated, persistent `smarthire_uploads` volume, and Caddy Let's Encrypt HTTPS verified live (`https://smarthire-rohit.duckdns.org/health`).
  - Deployed frontend on **Vercel** (`Root Directory = frontend`, `NEXT_PUBLIC_API_BASE_URL=https://smarthire-rohit.duckdns.org/api/v1`) → **https://smart-hire-drab-tau.vercel.app**.
  - Updated `CORS_ORIGINS` & `FRONTEND_URL` on EC2 and verified `OPTIONS /api/v1/auth/login` returns `access-control-allow-origin: https://smart-hire-drab-tau.vercel.app`.
  - Verified `/register` live on Vercel, then enabled **Google OAuth** (`google_oauth_enabled: true`) and **live Multi-LLM** (`ai_provider: gemini`, `ai_model: gemini-helium`, `ai_available: true`, `ai_fallback_providers: ["groq"]`) in EC2 `~/smarthire/.env` and verified both `/health` and `/api/v1/auth/config` live!
  - Logged `docs/session-logs/022-live-production-deployment.md`.

- **Per-Workspace Sender Name, Reply-To & Encrypted Custom SMTP (`ADR-019`, 2026-12-27):**
  - Installed `cryptography==45.0.7` (`backend/pyproject.toml`, `backend/requirements.txt`) and added `backend/app/core/crypto.py` (Fernet encryption, optional `SMTP_ENCRYPTION_KEY`).
  - Added 9 columns to `organizations` (`email_sender_name`, `email_reply_to`, `custom_smtp_enabled`, `custom_smtp_host`, `custom_smtp_port`, `custom_smtp_username`, `custom_smtp_password_encrypted`, `custom_smtp_from_email`, `custom_smtp_use_tls`) + Alembic migration `d1e2f3a4b5c6` (**applied live on PostgreSQL 16!**).
  - Upgraded `backend/app/services/email_service.py` with `resolve_org_email_config()` (`custom_smtp` → `platform_smtp` with org display name + `Reply-To` → `sandbox`) and automatic `SMTP_SSL` for port `465`.
  - Added `POST /api/v1/organizations/current/email/test` (Owner/Admin) and org-aware `GET /api/v1/communications/email-config`; ensured passwords are never returned or logged.
  - Upgraded `/dashboard/settings` (Email Sender Identity & Custom SMTP card + **Send Test Email**) and `/dashboard/communications` (org-aware banner + fixed unsaved-edits bug via 1-click **`Save & Approve`** and disabled stale sends).
- **AppShell Polish & HR Onboarding Guide (2026-12-27):**
  - Fixed sidebar/navbar `h-16` alignment (`shrink-0`, `min-h-0`), added invisible `.scrollbar-none` scrollbar, added persistent collapsible desktop sidebar icon rail (`PanelLeftClose`/`PanelLeftOpen` + `BrandLogo iconOnly`), removed `P2`/`P3`/`P4`/`P5` badges, and added searchable `/dashboard/how-to-use` HR handbook tab.
  - Seeded 5 published job openings with structured requirements inside `Newgen Technology pvt. ltd` workspace via `JobService.create_job()` (total 6 jobs).
  - Logged `docs/session-logs/019-workspace-custom-smtp-and-ui-polish.md`.

- **Layered Soft UI Background System & Premium Subtle Motion (2026-12-31):**
  - Extended `frontend/styles/design-tokens.css` with ambient lighting tokens, `--shadow-floating`/`--shadow-hover`, motion tokens (`180ms`/`300ms`/`600ms`), deep forest dark palette (`#14251F` main bg / `#20372E` card / `#243C33` raised / `#EDF3EC` text), slow GPU-only CSS keyframes (`ambient-float-a` 24s, `ambient-float-b` 28s, `ambient-drift` 34s), `.nm-hover-lift`, `.nm-band-alt`, and mandatory `@media (prefers-reduced-motion: reduce)`.
  - Created `frontend/components/background/soft-forest-background.tsx` (`SoftForestBackground`, `AmbientGlow`, `FloatingSurface`, `InsetSurface`, `SoftArcAccent` — all `aria-hidden` & `pointer-events-none`).
  - Enhanced `frontend/components/motion/motion-primitives.tsx` (`HeadingReveal`, `ScrollReveal`, `StaggerContainer`, `MotionCard`), added scroll-aware elevation to `MarketingNavbar`, upgraded `app/page.tsx` with alternating Soft Forest / Warm Ivory layered bands & subtle floating edge shapes, applied restrained ambient lighting in `AppShell` (zero floating shapes behind tables/Kanban), wrapped `/login`/`/register`/`/onboarding` in `SoftForestBackground variant="auth"`, staggered KPI entrances on `/dashboard`, and updated Dark Theme swatch label in `/dashboard/settings` (`#14251F`).
  - Verified `tsc --noEmit` (`0` errors) and `next build` webpack compile (`✓ Compiled successfully in 27.4s`, type validation passed); final `Collecting page data` hit concurrent host `next dev` writing `static/development/_buildManifest.js` into shared `.next/` — stop `next dev` once to run clean final `next build`.
  - Logged `docs/session-logs/025-layered-soft-ui-background-and-motion.md`.

- **Soft Forest Neumorphism Complete UI Redesign (`ADR-022`, 2026-12-31):**
  - Created `frontend/styles/design-tokens.css` (Light `#EAEFE8` & Dark `#202C27` dual-direction shadow & color tokens, radii, spacing), `frontend/components/theme/theme-provider.tsx` (`ThemeProvider`, `ThemeToggle`, `localStorage: smarthire_theme`), and `frontend/components/ui/command-palette.tsx` (`Ctrl/Cmd + K`).
  - Upgraded `tailwind.config.ts` (`darkMode: "class"`, CSS-variable tokens, Plus Jakarta Sans), `app/globals.css`, `app/layout.tsx` (non-blocking Plus Jakarta Sans `<link>` + anti-flash script), `components/ui/primitives.tsx` (`"use client"`, full Soft UI buttons/inputs/cards/badges/`Dialog`/`Skeleton`/`DataTableContainer`), `components/auth/google-auth-button.tsx`, `components/layout/app-shell.tsx`, and all marketing components (`navbar`, `footer`, `dashboard-preview`, `faq-accordion`).
  - Redesigned all 21 `page.tsx` routes: public landing (`/` with `"Recruit Smarter. Hire Better. Grow Faster."` hero), `/login`, `/register`, `/onboarding`, `/jobs`, `/privacy`, `/terms`, `/auth/callback`, Bento `/dashboard`, Master-Detail `/dashboard/candidates`, recessed-column Kanban `/dashboard/applications`, dark-aware Recharts `/dashboard/analytics`, `/dashboard/assistant`, Appearance card in `/dashboard/settings`, `/dashboard/team`, `/dashboard/onboarding`, and token-upgraded `/dashboard/{communications,interviews,jobs,resumes,how-to-use}`.
  - Zero new npm dependencies, zero backend/schema changes; verified `tsc --noEmit` (`0` errors) and `next build` (`24/24` static pages in `17.4s`).
  - Logged `docs/session-logs/024-soft-forest-neumorphism-redesign.md`.

- **Hygiene, Memory Doc Sync & Dashboard AI Badge Fix (2026-12-31):**
  - Fixed hardcoded `(₹0 mode)` suffix in `frontend/app/dashboard/page.tsx` so `AI Engine: <PROVIDER>` displays `(₹0 mode)` only for `mock` and `(live)` for live providers (`gemini`, `groq`, `nvidia`).
  - Untracked 7 legacy synthetic `.docx` artifacts from the Git index under `storage/` via `git rm --cached` (local copies preserved on disk; `storage/` already in `.gitignore`).
  - Reconciled stale status/next-action entries across `PROJECT_CONTEXT.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_PROGRESS.md`, `docs/CURRENT_TASK.md`, and `docs/CHANGELOG.md`.
  - Logged `docs/session-logs/023-hygiene-doc-sync-and-dashboard-badge.md`.

- **Candidate Creation Autopilot Parity Fix (2026-12-27):**
  - Wired `AutopilotService(self.db).on_application_received(...)` into `CandidateService.create_candidate()` whenever `payload.job_id` is provided (flushing `Application` to obtain `created_app_id`, committing first, matching `ApplicationService.create_application()`), with no breaking change to `CandidateResponse`.
  - Updated `backend/tests/test_phase7_autopilot.py` (verifies auto-match + confirmation draft when `autopilot_enabled=True`, and zero auto-match / zero comms when `autopilot_enabled=False`) and `backend/tests/test_phase4_automation.py` (checks deleted `comm_id` is absent rather than asserting entire org comms list is empty).
  - Re-ran full `ruff` (`0` errors) and `pytest` (`49 passed, 0 warnings in 44.77s`).
  - Logged `docs/session-logs/018-candidate-create-autopilot-fix.md`.

## Currently Being Developed

- None — session closed cleanly for handover. See [`CURRENT_TASK.md`](./CURRENT_TASK.md).

## Pending Tasks

- **Phase 2 remaining item:** Duplicate candidate detection with manual review path (never auto-merge).
- **Optional enhancements:** AI analytics narrative reports; Redis background queue only if bulk processing scale requires it (deferred — ₹0 target).
- **Pre-commercial follow-ups (`docs/TODO.md`):** Playwright E2E smoke suite, `HttpOnly` cookie + CSRF token migration, free encrypted object storage (e.g., Cloudflare R2), and online dependency security audit (`pnpm audit`, `pip-audit`).
- **Manual production verification:** Test Custom SMTP `Send Test Email` and PDF/DOCX upload persistence across `backend` restart on EC2; rotate DuckDNS token; inspect EC2 logs for why JD Draft fell back from `gemini-helium` to `groq · openai/gpt-oss-20b`.

## Known Issues / Environment Notes

- 7 legacy synthetic `.docx` test artifacts under `storage/` have been removed from the Git index (`git rm --cached`, staged for commit); local copies remain on disk and are ignored by `.gitignore`.
- Next.js dev overlay showed `"1 Issue"` in a prior user screenshot; not yet inspected in browser devtools.
- Live Gmail SMTP inbox delivery and browser E2E walkthrough await manual user testing on production / after restarting `uvicorn`.
- `email-validator` enforces RFC 6761 and rejects `.local` / `.invalid` synthetic domains; all tests and `scripts/seed_dev.py` use RFC 2606 `example.com` addresses instead.
- Windows host listeners occupy ports `5432` and `5433`; Docker Compose PostgreSQL 16 runs on **`127.0.0.1:5439`** via `${POSTGRES_PORT:-5432}`.
- PowerShell execution policy blocks `.ps1` shims for `npm`/`pnpm`; use `npm.cmd`/`pnpm.cmd`.
- Avoid running `next build` simultaneously with an active `next dev` server sharing `.next/`.

## Tests Completed

| Check | Command | Result |
|---|---|---|
| Backend unit, API, RBAC, tenant isolation, multi-LLM, discovery, embeddings, OAuth, Phases 2–7, custom SMTP + RBAC redaction & Alembic round-trip tests | `backend\.venv\Scripts\pytest.exe backend -v` | **PASS** — **51 passed, 0 warnings in 29.48s** (2026-12-31) |
| Live PostgreSQL 16 Alembic revision | `alembic current` (from `backend/`) | **PASS** — `d1e2f3a4b5c6 (head)` (prior session) |
| Live Docker PostgreSQL 16.16 migration & seed | `alembic upgrade head → downgrade base → upgrade head` + `seed_dev.py` (`127.0.0.1:5439`) | **PASS** — 22 tables created (21 domain + `alembic_version`), 3 jobs / 5 candidates / 5 apps seeded (prior session) |
| Offline PostgreSQL DDL generation | `alembic upgrade head --sql` (`postgresql+psycopg://...`) | **PASS** — 22 `CREATE TABLE` statements (21 domain + `alembic_version`) (prior session) |
| Python lint & formatting | `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts` | **PASS** — All checks passed (0 errors, 2026-12-31) |
| Synthetic DB seed (updated schema) | `backend\.venv\Scripts\python.exe scripts\seed_dev.py` | **PASS** — Seeded `Kaveri Tech Solutions` (3 jobs, 5 candidates, 1 org) (prior session) |
| Frontend TypeScript strict check | `pnpm.cmd --dir frontend run typecheck` | **PASS** — 0 errors (2026-12-31) |
| Frontend production build | `pnpm.cmd --dir frontend run build` | **PASS** — 24/24 static pages built cleanly in 18.6s (Next.js 15.5.31, 2026-12-31) |
| Secret & `.env` hygiene scan | PowerShell recursive regex + filename scan | **PASS** — 0 stray `.env` files, 0 secret matches (prior session; re-check before commit) |

## Next Implementation Milestone

**All Phase 0–7 milestones and live production deployment are complete.** Recommended next task (in roadmap priority order):
1. **Duplicate candidate detection (manual review path only — never auto-merge)** — last unchecked Phase 2 core item in [`docs/DEVELOPMENT_ROADMAP.md`](./DEVELOPMENT_ROADMAP.md).
2. **Pre-commercial follow-ups (`docs/TODO.md`):** Playwright E2E smoke suite, `HttpOnly` cookie + CSRF token migration, free encrypted object storage (Cloudflare R2), and online dependency security audit.

## Recently Modified Files

- Root: `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `README.md`, `.gitignore`, `.env.example`, `docker-compose.yml`
- Docs: `docs/PRD.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md`, `docs/API_DOCUMENTATION.md`, `docs/AI_AGENT_DESIGN.md`, `docs/SECURITY_PRIVACY.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_PROGRESS.md`, `docs/DECISIONS.md`, `docs/DESIGN_SYSTEM.md`, `docs/GOOGLE_OAUTH_SETUP.md`, `docs/CURRENT_TASK.md`, `docs/CHANGELOG.md`, `docs/agents/UI_UX_AGENT.md`, `docs/session-logs/001-foundation-multi-llm-smarthire.md`
- AI Engine: `ai_engine/{__init__,config,router}.py`, `ai_engine/providers/{__init__,base,mock,openai_compat,gemini,groq,nvidia,registry,factory}.py`
- Backend: `backend/{pyproject.toml,requirements.txt,alembic.ini}`, `backend/alembic/{env.py,script.py.mako}`, `backend/app/services/{ai_service,google_oauth_service,...}.py`, `backend/app/api/v1/{ai,auth,...}.py`, `backend/tests/{conftest,test_auth_and_isolation,test_jobs_candidates_pipeline,test_ai_provider,test_google_oauth}.py`
- Scripts: `scripts/seed_dev.py`
- Frontend: `frontend/public/brand/*.svg`, `frontend/{package.json,tsconfig.json,next.config.mjs,postcss.config.mjs,tailwind.config.ts}`, `frontend/{app,components,features,lib,types}/...`
