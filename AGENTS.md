# AGENTS.md — Engineering Rules for Coding Agents (OpenCode, Antigravity & Others)

> **Official Brand:** **SmartHire** — *Hire Smarter. Grow Faster.* (repo directory retained as `hireflow-ai/`)
> **Canonical source of truth:** [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md)

## 1. Mandatory Startup Protocol

At the start of every session:

1. Read [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) in full.
2. Read [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md).
3. Read [`docs/CURRENT_TASK.md`](./docs/CURRENT_TASK.md).
4. Read [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md) and [`docs/DECISIONS.md`](./docs/DECISIONS.md).
5. Inspect the repository layout and `git status` (verify actual code before trusting docs).
6. Continue incrementally from the actual implementation — do not assume planned features exist and do not rewrite existing working code from scratch.

## 2. Architecture & Code Organization

HireFlow AI uses a **modular monolith** architecture:

- `frontend/` — Next.js (App Router), React, TypeScript (`strict: true`), Tailwind CSS, reusable UI primitives, feature-oriented modules under `features/`.
- `backend/` — Python, FastAPI (`/api/v1`), Pydantic v2, SQLAlchemy 2.x, Alembic migrations, PostgreSQL (with SQLite supported solely for zero-dependency fast unit/integration tests when explicitly documented; PostgreSQL remains the target relational DB).
  - `app/api/v1/` — Thin HTTP route handlers only (parse/validate request, resolve auth/tenant, call service, return response schema).
  - `app/core/` — Config, security (password hashing, JWT), logging, error handlers.
  - `app/db/` — Engine, session management, SQLAlchemy base.
  - `app/models/` — SQLAlchemy ORM models (never returned directly from API routes).
  - `app/schemas/` — Pydantic request/response schemas.
  - `app/repositories/` — Data-access queries scoped by `organization_id`.
  - `app/services/` — Business rules, orchestration, audit logging.
  - `app/permissions/` — Role and permission helpers.
- `ai_engine/` — Provider-agnostic LLM adapter (`mock`, Gemini, Groq, NVIDIA), prompt templates, strict Pydantic output schemas, LangChain/LangGraph workflows, permission-checked tools.
- `docs/` — Living product, architecture, schema, API, AI, security, roadmap, decisions, and progress docs.

## 3. Technology & Budget Standards

- **Zero-budget rule (₹0 target):** Do not add paid APIs, paid SaaS dependencies, billing flows, Ollama, or large local LLMs.
- **No vendor lock-in for LLMs:** Never hardcode a single LLM provider inside business logic. Route all LLM calls through `ai_engine/providers/`.
- **Mock provider mandatory:** Automated tests and keyless local dev must run cleanly using the `mock` AI provider.
- **Justify dependencies:** Avoid adding heavy or redundant packages. Explain any significant new dependency in `docs/DECISIONS.md`.
- **Keep Windows PowerShell compatibility in mind** for local developer scripts and README instructions.

## 4. Coding & Quality Rules

1. **TypeScript strict mode** — avoid `any`; type API contracts and component props explicitly.
2. **Python type hints** on all functions, methods, and module boundaries.
3. **RESTful versioned APIs** under `/api/v1` with clear status codes, pagination/filtering for lists, and consistent JSON error shapes.
4. **Never trust raw LLM outputs** — validate every structured AI response with Pydantic, store provenance/uncertainty, and surface parse/provider failures explicitly.
5. **Never duplicate business logic** across routes, components, or agents.
6. **Handle loading, empty, error, and success states** in every UI view.
7. **Every interactive UI control** (button, form, filter, nav link) must have real, defined behavior connected to the backend or documented client state — no dead stubs.
8. **Use synthetic data only** for seed scripts, fixtures, tests, demos, and screenshots.
9. **Public-first product & honest UI:** Always keep `/` as the public landing page (never redirect unauthenticated visitors to `/dashboard`). Never fabricate testimonials, logos, stats, or compliance badges. Read `docs/DESIGN_SYSTEM.md` and `docs/agents/UI_UX_AGENT.md` before UI edits.
10. **Real OAuth & zero secrets in frontend:** Google OAuth uses backend authorization-code flow with signed CSRF `state`; never expose `GOOGLE_CLIENT_SECRET` or AI keys to `frontend/`.

## 5. Security, Privacy & Responsible AI Rules

1. **Password hashing:** Use strong salted hashing (Argon2 or bcrypt). Never store plaintext passwords or log credentials.
2. **Auth & RBAC:** Verify JWT/session tokens and role permissions on the backend for every protected endpoint. Hiding UI elements is not authorization.
3. **Tenant isolation:** Every tenant-owned table and query must be scoped by `organization_id` derived from verified membership — never trust a client-supplied `organization_id` without checking membership server-side.
4. **Secrets management:** Never commit `.env` or hardcode secrets. Keep `.env.example` up to date with placeholder values only. Never expose AI provider keys to `frontend/`.
5. **File uploads:** Validate MIME type, extension, size, and content signature; use generated storage keys (never user filenames) to prevent path traversal.
6. **No sensitive data in logs:** Do not log passwords, tokens, raw resume text, or candidate PII.
7. **Audit logging:** Record sensitive actions (auth, org/member changes, job publishing, stage changes, deletions, AI runs).
8. **Responsible AI boundaries:**
   - AI must never autonomously hire, reject, or hide candidates.
   - Do not use age, gender, religion, caste, ethnicity, disability, marital status, photos, or proxies in matching/scoring.
   - Missing resume info means `"not_found"` / `"unknown"`, never proof a candidate lacks the skill.
   - Every AI recommendation must show evidence and remain editable/overridable by a human recruiter.

## 6. Testing Requirements

Before marking any milestone done:

- Backend: run `pytest` (unit, API integration, auth/RBAC, and tenant isolation tests). Use mocked AI providers in tests.
- Frontend: run TypeScript type check (`tsc --noEmit`), lint, and build/tests.
- Verify real user flows end-to-end when the environment allows.
- Never claim a command or test passed unless you actually executed it and saw the output. Report skipped/blocked checks explicitly.

## 7. Documentation Maintenance Rules

After each meaningful task, update:

- `docs/PROJECT_PROGRESS.md` (status, completed items, modified files, test results, known bugs, next milestone).
- `docs/CURRENT_TASK.md` (exact active task status, blockers, next action).
- `docs/CHANGELOG.md` (chronological record of meaningful changes).
- `docs/DECISIONS.md` (new architectural or technical decisions).
- `docs/session-logs/` (append a **new sequential numbered session report**; never overwrite older logs).
- `PROJECT_CONTEXT.md` (if product scope, brand, stack, or core policies changed).
- `README.md` (if setup, env vars, or run commands changed).
- Never erase historical decisions; record superseding decisions chronologically.
