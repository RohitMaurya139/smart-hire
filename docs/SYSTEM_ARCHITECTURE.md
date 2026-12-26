# System Architecture — HireFlow AI

> **Pattern:** Modular Monolith (Frontend + Backend API + AI Engine package)
> **Constraint:** Zero-budget local development first; no premature microservices.
> **Source of Truth:** [`../PROJECT_CONTEXT.md`](../PROJECT_CONTEXT.md)

---

## 1. High-Level Component Diagram

```mermaid
flowchart TB
    Browser["Browser (Recruiter / Admin / Interviewer / Candidate)"]
    FE["Next.js Frontend (App Router, TypeScript strict, Tailwind CSS)"]
    API["FastAPI Backend (/api/v1)"]

    subgraph Core["Backend Modular Monolith"]
        Auth["Auth & RBAC Dependencies"]
        Services["Domain Services (Org, Job, Candidate, Application, Resume, Matching, Interview, Comms, Analytics, Audit)"]
        Repos["Repositories (Tenant-Scoped Queries)"]
        DBLayer["SQLAlchemy 2.x + Alembic"]
    end

    subgraph AI["AI Engine Package (ai_engine/)"]
        Router["Provider Registry & Fallback Router"]
        Providers["Providers: Mock | Gemini | Groq | NVIDIA"]
        Workflows["LangGraph Workflows & Chains"]
        Schemas["Strict Pydantic Output Schemas"]
        Tools["Permission-Checked Assistant Tools"]
    end

    PG[("PostgreSQL (+ pgvector later)")]
    FS[("Local Storage Abstraction (backend/storage/)")]
    LLM["External Free-Tier LLM APIs (Optional)"]

    Browser -->|HTTPS / JSON| FE
    FE -->|REST JSON + Bearer JWT| API
    API --> Auth --> Services
    Services --> Repos --> DBLayer --> PG
    Services --> FS
    Services --> Workflows
    Workflows --> Schemas
    Workflows --> Tools --> Services
    Workflows --> Router --> Providers
    Providers -.->|Backend-only API keys| LLM
```

## 2. Repository Boundaries

```text
hireflow-ai/
├── frontend/      # Next.js App Router UI (no DB access, no LLM API keys)
├── backend/       # FastAPI REST API, SQLAlchemy models, Alembic, services, tests
├── ai_engine/     # Reusable Python AI layer (providers, prompts, schemas, workflows, tools)
├── docs/          # Permanent specs, schema, API, AI, security, roadmap, progress, decisions
├── scripts/       # Developer helper scripts (seed synthetic data, checks)
└── docker-compose.yml
```

### Dependency Direction Rules

1. `frontend` communicates **only** with `backend` via `/api/v1/*` JSON HTTP endpoints.
2. `backend/app/api/v1/*` (routers) depend on `schemas/`, `permissions/`, and `services/`. Routers contain **zero** direct SQL queries or complex business logic.
3. `backend/app/services/*` hold business rules, transaction orchestration, audit logging, and calls to `repositories/` and `ai_engine/`.
4. `backend/app/repositories/*` isolate SQLAlchemy queries and **require** `organization_id` for every tenant-owned query.
5. `ai_engine/` must remain backend-agnostic where possible (no direct DB session imports). Any tool executing DB reads/writes receives a scoped callback/service interface that enforces `user`, `role`, and `organization_id`.

## 3. Multi-Tenancy Strategy

- **Model:** Shared database, shared schema, strict row-level tenant isolation via `organization_id` foreign key on every tenant-owned table.
- **Resolution:** Each authenticated request extracts `user_id` from the signed JWT and verifies active membership in `organization_members` (using the token's `org_id` claim or verified `X-Organization-Id` header checked against DB membership).
- **Defense in Depth:**
  1. FastAPI dependency resolves `CurrentContext(user, organization, role)`.
  2. Permission checker enforces role rules (`owner`, `admin`, `recruiter`, `interviewer`).
  3. Repository methods explicitly filter `.where(Model.organization_id == org_id)`.
  4. Automated cross-tenant isolation tests verify `404`/`403` when Org B accesses Org A IDs.

## 4. Database & Storage Abstraction

- **Primary Database:** PostgreSQL 16 (via `docker-compose.yml` for local dev).
- **Fast Automated Testing:** SQLAlchemy 2.x models use portable column types (`String(36)` UUID strings, `JSON` mapped to `JSONB` on Postgres where needed, UTC-aware timestamps) so unit/API integration tests run reliably against SQLite in-memory **and** against PostgreSQL without altering business code.
- **File Storage:** `StorageBackend` protocol with `LocalFilesystemStorage` implementation storing files under `backend/storage/{org_id}/{uuid}.{ext}` (never user-supplied paths). Swappable later for S3-compatible free object storage if verified free.
- **Async / Background Work:** MVP executes lightweight operations synchronously with clear status fields (`uploaded → processing → completed | failed | needs_review`). Redis + worker queue will be introduced only in Release 2 when bulk parsing volume justifies the operational complexity.

## 5. AI Integration Architecture

- **Provider Abstraction:** `BaseLLMProvider` interface exposing `generate_text()`, `generate_structured()`, `get_metadata()`, and `health_check()`.
- **Configured Providers (via env vars):**
  - `mock` (default when no API key is configured — deterministic, zero network, zero cost).
  - `gemini` (Google Gemini free tier — evaluated first when `GEMINI_API_KEY` is provided).
  - `groq` (Groq free tier — fast alternative/fallback).
  - `nvidia` (NVIDIA NIM free endpoints — optional).
- **No Silent Cost / Silent Failure:** If a configured live provider hits quota/rate limits or fails, `ai_engine` retries with bounded backoff, optionally falls back only to an explicitly configured `AI_FALLBACK_PROVIDER`, logs provider/model/status/error class (never resume PII), and raises a typed domain error when exhausted.
- **Auditability:** Every AI execution writes an `ai_runs` record containing `task_type`, `provider`, `model`, `prompt_version`, `status`, `latency_ms`, `token_usage` (if reported), and `error_summary`.

## 6. Frontend Architecture

- **Framework:** Next.js App Router + React + TypeScript (`strict: true`) + Tailwind CSS.
- **Structure:**
  - `app/` — Routes & layouts (`/` public landing page, `/jobs` public job board, `/privacy`, `/terms`, `/login`, `/register`, `/auth/callback`, `/onboarding` first-time workspace setup, `/dashboard/*` authenticated workspace).
  - `components/ui/` — Reusable accessible primitives (buttons, inputs, badges, cards, dialogs, tables, empty/loading states).
  - `components/motion/` — Shared `MotionConfig` + reduced-motion-safe reveal/entrance primitives (`framer-motion`).
  - `components/marketing/` — Public landing page sections, navbar, footer, interactive product preview, FAQ accordion.
  - `components/layout/` — Authenticated app sidebar, topbar (profile menu, notifications, quick actions), org badge, mobile drawer.
  - `features/` — Domain modules (`auth`, `jobs`, `candidates`, `applications`, `analytics`, `settings`).
  - `lib/` — Typed API client, auth session helper, formatters, constants.
  - `types/` — Shared TypeScript interfaces mirroring backend Pydantic schemas.
- **Auth Token & OAuth Handling:** Supports **real Google OAuth 2.0 Authorization Code flow** (`/api/v1/auth/google/start` → Google → `/api/v1/auth/google/callback` → `/auth/callback`) with HMAC-signed CSRF `state`, first-time `/onboarding` redirect when the user has no organization yet, and local email/password login for keyless dev testing. Returning authenticated users land in `/dashboard`; logout clears the session and returns to `/`. (Production hardening phase evaluates HttpOnly cookie migration + CSRF protection as documented in `SECURITY_PRIVACY.md`.)

## 7. Local Development Architecture (₹0)

| Service | Local Option | Cost |
|---|---|---|
| Frontend | Next.js dev server (`localhost:3000`) | ₹0 |
| Backend API | FastAPI + Uvicorn (`localhost:8000`) | ₹0 |
| Database | PostgreSQL via Docker Compose (or SQLite fallback flag strictly for local smoke tests if Docker isn't running) | ₹0 |
| File Storage | Local disk (`backend/storage/`, gitignored) | ₹0 |
| AI Provider | `mock` by default; user's free-tier Gemini/Groq/NVIDIA key optional | ₹0 |
| Observability | Structured Python logging + `ai_runs` DB table (Langfuse optional in R2) | ₹0 |
