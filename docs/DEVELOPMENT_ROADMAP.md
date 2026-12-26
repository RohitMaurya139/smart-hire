# Development Roadmap — SmartHire

> **Execution Model:** Incremental, runnable milestones. Zero-budget (₹0) constraints respected at every phase.

---

## Phase 0 — Project Foundation *(Complete & Verified)*
- [x] Inspect workspace and runtime environment (`Python 3.12.6`, `uv`, `Node 24`, `pnpm 10`, `Docker 29`).
- [x] Reconcile `PROJECT_CONTEXT.md` as permanent source of truth (preserving original `HireFlow_AI_PROJECT_CONTEXT.md`).
- [x] Create `GEMINI.md` and `AGENTS.md` persistent memory rules.
- [x] Author full `docs/` suite (`PRD`, `SYSTEM_ARCHITECTURE`, `DATABASE_SCHEMA`, `API_DOCUMENTATION`, `AI_AGENT_DESIGN`, `SECURITY_PRIVACY`, `DEVELOPMENT_ROADMAP`, `PROJECT_PROGRESS`, `DECISIONS`).
- [x] Configure `.gitignore`, `.env.example`, `docker-compose.yml`, `README.md`, and monorepo layout.

## Phase 1 — MVP Foundation *(Complete & Verified)*
- [x] FastAPI backend scaffold (`/api/v1`), config, SQLAlchemy 2.x base, Alembic setup, security helpers (bcrypt + JWT), RBAC, tenant-scoped repositories.
- [x] Phase 1 DB models: `users`, `organizations`, `organization_members`, `invitations`, `jobs`, `job_requirements`, `candidates`, `applications`, `activity_logs`, `ai_runs`.
- [x] Auth API (`/register`, `/login`, `/me`, `/logout`), Organization & Team Members API, Jobs CRUD + Public Jobs API, Candidates CRUD, Applications & Manual Stage Transitions, Analytics Overview, Audit Logs.
- [x] `ai_engine/` provider-agnostic skeleton with `mock` provider and strict Pydantic base types.
- [x] Next.js (App Router, TypeScript strict, Tailwind CSS) frontend foundation: Landing page, Register/Login, App Shell (all planned nav entries cleanly structured), Overview Dashboard, Jobs CRUD & Detail, Candidates, Applications/Pipeline view, Team & Settings.
- [x] Synthetic seed script for local exploration.
- [x] Automated backend tests (auth, RBAC, jobs, candidates, applications, analytics, **cross-tenant isolation**).
- [x] Verify frontend build/typecheck and backend startup.

## Phase 1.5 — Public Landing Page, Design System & Google OAuth Experience *(Complete & Verified)*
- [x] Create `docs/agents/UI_UX_AGENT.md`, `docs/DESIGN_SYSTEM.md`, and `docs/GOOGLE_OAUTH_SETUP.md`.
- [x] Update `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `SYSTEM_ARCHITECTURE.md`, and `DECISIONS.md` (`ADR-011`, `ADR-012`).
- [x] Add `framer-motion` wrapped in `<MotionConfig reducedMotion="user">` + reusable motion primitives.
- [x] Upgrade `/` to the full 11-section premium public landing page (zero fabricated logos/testimonials/metrics), plus real `/privacy` and `/terms` pages.
- [x] Implement real backend Google OAuth 2.0 Authorization Code flow (`/auth/config`, `/auth/google/start`, `/auth/google/callback`, `/auth/onboarding/me`, `/auth/onboarding/organization`, `/auth/onboarding/accept-invite`).
- [x] Add frontend **Continue with Google** button, `/auth/callback` handler, and `/onboarding` workspace creation/invite acceptance flow.
- [x] Upgrade authenticated `/dashboard` AppShell with quick actions menu, notifications popover (from real audit events), user profile menu, and logout → `/`.

## Phase 2 — Resume Intelligence (Release 1 Core) *(Core Complete & Verified)*
*Dependencies: Phase 1 auth/jobs/candidates + centralized `LLMRouter` (`ai_engine/`) complete.*
- [x] Local storage abstraction (`StorageBackend` + safe PDF/DOCX validation).
- [x] Public job apply form with explicit consent capture (`POST /api/v1/public/jobs/{job_id}/apply` + `/jobs` Apply panel).
- [x] Resume upload and local text extraction (`pypdf` / `python-docx`).
- [x] DB models: `resume_files`, `candidate_skills`, `candidate_experiences`, `candidate_education`, `matching_runs`, `matching_evidence`. *(Initial Alembic migration revision + live PostgreSQL verification remaining.)*
- [x] Live free-tier LLM adapters (`gemini`, `groq`, `nvidia`) verified via `/models` discovery.
- [x] Structured resume parsing workflow with strict Pydantic schema, provenance, and `/dashboard/resumes` inspector UI.
- [x] Explainable job-relevance matching workflow (`evidence_found`, `not_found`, `needs_verification` + deterministic coverage calculation).
- [ ] Duplicate candidate detection (manual review path only — never auto-merge).
- [x] File upload security tests + mocked AI validation tests + cross-tenant isolation tests.

## Phase 3 — AI Recruitment Workflows *(Complete & Verified)*
*Dependencies: Phase 2 parsed profiles + matching evidence + `create_ai_router()`.*
- [x] Interview Preparation workflow (technical/behavioral/HR questions, difficulty, rubrics, draft approval, human feedback separation, `/dashboard/interviews`).
- [x] Side-by-side candidate comparison (`GET /api/v1/assistant/compare` evidence matrix, never opaque ranking).
- [x] AI Recruiter Assistant with allowlisted read-only tools first + mandatory human-confirmation guardrail (`/dashboard/assistant`).
- [x] AI JD drafting & inclusive-language suggestions (never auto-published; JD Draft Studio tab in `/dashboard/assistant`).
- [ ] Optional LangGraph multi-node supervisor orchestration & AI analytics narrative reports (scheduled for Phase 4/5 polish).

## Phase 4 — Recruitment Automation *(Complete & Verified)*
*Dependencies: Phase 1 applications pipeline + Phase 3 interview prep.*
- [x] Interactive drag-and-drop Kanban pipeline board (`/dashboard/applications`) with human confirmation dialog, editable reason, accessible dropdown fallback, and audit trail.
- [x] Interview scheduling workspace enhancements (`scheduled`, `completed`, `cancelled`, `rescheduled`, `datetime-local` scheduling/rescheduling, `PATCH /api/v1/interviews/{id}`, timezone-safe invite refresh, quick link to Communications).
- [x] Communication drafts workflow (`communications` table, `ai_engine/workflows/comm_drafter.py`, `/api/v1/communications/*`, `/dashboard/communications`, human edit & approval gate, copy/local-sandbox logging — zero fake external email sending).
- [x] In-app activity notifications & paginated/filterable Organization Activity Timeline on `/dashboard/analytics`.
- [ ] Optional background queue (Redis) only if bulk processing warrants it (deferred — zero-budget ₹0).

## Phase 5 — Analytics & SaaS Readiness *(Complete & Verified)*
*Dependencies: Phase 1 analytics/RBAC + Phase 4 scheduling/pipeline timestamps.*
- [x] Rich Recharts funnel, applications-by-date trend, applications-by-job horizontal bar, stage conversion & time-to-hire (`GET /api/v1/analytics/detailed`, `/dashboard/analytics`).
- [x] Organization administration enhancements: member deactivation/reactivation (protects self & last owner), invitation revoke (`/members/{id}`, `/members/{id}/reactivate`, `/members/invitations/{id}/revoke`).
- [x] Advanced candidate filtering (`location`, `min_experience`, `max_experience`, `skill`, `consent_only`) & privacy-safe CSV export (`GET /api/v1/candidates/export`).
- [x] Usage metering (`ai_runs` breakdown by provider/task on `/dashboard/analytics`) without forced billing.
- [x] Onboarding module (`onboarding_records`, `/api/v1/onboarding-records`, `/dashboard/onboarding`: joining date, checklist, internal offer draft).

## Phase 6 — Testing, Hardening & Free-Tier Deployment
*Dependencies: Phases 1–5 feature-complete; `next` CVE patch & PostgreSQL Alembic verification.*
- [ ] Full Playwright E2E test suite for core MVP journeys.
- [ ] PostgreSQL + Docker Compose full-stack verification and migration tests.
- [ ] `HttpOnly` cookie session hardening + CSRF protection + rate limiting.
- [ ] Security audit, dependency audit, performance tuning.
- [ ] Evaluate currently available ₹0 hosting options (e.g. Vercel hobby + free backend/DB tiers) with limits clearly documented.
