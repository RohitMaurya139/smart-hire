# Architectural Decision Log — SmartHire *(formerly working title: HireFlow AI)*

> Record significant product, architecture, dependency, schema, and security decisions chronologically. Never erase prior decisions — mark superseded entries explicitly.

---

## ADR-001 — Preserve Original Context File & Create Canonical `PROJECT_CONTEXT.md`
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Keep the pre-existing `HireFlow_AI_PROJECT_CONTEXT.md` intact and create a byte-for-byte canonical copy at `PROJECT_CONTEXT.md`.
- **Rationale:** The master prompt and tooling instructions reference `PROJECT_CONTEXT.md` at the repo root, while engineering rules forbid deleting existing files without user approval.
- **Alternatives Considered:** Renaming/deleting `HireFlow_AI_PROJECT_CONTEXT.md` (rejected to preserve original artifact).
- **Consequences:** Both files match initially; future updates go into `PROJECT_CONTEXT.md` (and note any divergence).

## ADR-002 — Modular Monolith Over Microservices
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Build HireFlow AI as a modular monolith (`frontend/`, `backend/`, `ai_engine/`) in a single monorepo.
- **Rationale:** Minimizes operational overhead, keeps local development fast and ₹0, enables clean transactional integrity in PostgreSQL, and allows future extraction only if scale demands it.
- **Alternatives Considered:** Separate microservices per domain (rejected as premature complexity for MVP).
- **Consequences:** Strict module boundaries enforced by code review and dependency direction rules (routers → services → repositories → models).

## ADR-003 — Shared-Schema Multi-Tenancy with Mandatory `organization_id`
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Every tenant-owned table includes a non-null indexed `organization_id` column. All repository queries require `organization_id` resolved server-side from verified JWT + `organization_members`.
- **Rationale:** Simple, free, scalable for hundreds/thousands of SMB tenants on a single PostgreSQL instance, with defense-in-depth against IDOR.
- **Alternatives Considered:** Database-per-tenant or schema-per-tenant (rejected due to migration overhead and free-tier DB limits).
- **Consequences:** Automated cross-tenant isolation tests are mandatory for every domain router. Cross-tenant resource access returns `404` to avoid revealing resource existence.

## ADR-004 — Provider-Agnostic AI Layer with Mandatory `mock` Provider
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Route all LLM interactions through `ai_engine/providers/` behind a common interface supporting `mock` (default when no API key is configured), plus `gemini`, `groq`, and `nvidia` free-tier adapters added in Phase 2.
- **Rationale:** Enforces ₹0 budget constraint, prevents vendor lock-in, guarantees automated tests never call paid/external APIs, and handles free-tier quota exhaustion gracefully.
- **Alternatives Considered:** Hardcoding Gemini or OpenAI SDK directly inside FastAPI routes (rejected). Using Ollama locally (rejected due to laptop memory constraints and project rules).
- **Consequences:** Slightly more upfront interface code, repaid by clean testing, resilience, and swappable models.

## ADR-005 — Portable SQLAlchemy 2.x Types for PostgreSQL Target + SQLite Tests
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Target PostgreSQL 16 (via Docker Compose locally and free tier later), using portable SQLAlchemy 2.x column types (UUID strings `String(36)`, `JSON`, UTC `DateTime(timezone=True)`) so unit/integration tests run on SQLite in-memory without requiring a running Postgres daemon.
- **Rationale:** Enables fast, zero-dependency `pytest` runs on developer machines and in environments where Docker Desktop may not be active.
- **Alternatives Considered:** PostgreSQL-only `UUID`/`JSONB` requiring Docker for every test (slower DX in sandbox/offline environments).
- **Consequences:** Alembic migrations remain Postgres-compatible; before production deployment, run full integration verification against real PostgreSQL 16.

## ADR-006 — Password Hashing with `bcrypt` Directly & JWT with `PyJWT`
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Use `bcrypt` directly (avoiding unmaintained `passlib` warnings on Python 3.12+) and `PyJWT` for signed HS256 access tokens.
- **Rationale:** Minimal, well-maintained, zero-cost, Python 3.12-compatible security libraries.
- **Alternatives Considered:** `passlib[bcrypt]` (known compatibility friction with newer `bcrypt>=4.1`), `python-jose` (less actively maintained).
- **Consequences:** Explicit, readable helper functions in `backend/app/core/security.py`.

## ADR-007 — `uv` for Python Virtual Environment & Package Management
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Use `uv` (already installed, `0.14.0`) with `backend/pyproject.toml` / `requirements.txt` and `Python 3.12.6` to create `backend/.venv`.
- **Rationale:** System `py` launcher has no registered interpreter, while `uv` reliably detects `Python 3.12.6` and installs packages quickly with zero cost.
- **Alternatives Considered:** Global `pip` install (rejected to keep dependencies isolated).
- **Consequences:** Fast reproducible local Python setup documented in `README.md`.

## ADR-008 — Next.js App Router + Tailwind CSS + Lucide Icons + Clean Custom UI Primitives
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Build the frontend using Next.js (App Router), React, TypeScript strict mode, Tailwind CSS, `lucide-react`, and lightweight accessible `shadcn/ui`-style components under `frontend/components/ui/` (built with `clsx` + `tailwind-merge`).
- **Rationale:** Matches `PROJECT_CONTEXT.md` stack, keeps bundle lean and zero-cost, avoids bloated component dependencies, and gives full design consistency for an enterprise B2B SaaS look.
- **Alternatives Considered:** Heavy component suites like MUI/AntD (rejected for bundle weight and generic look).
- **Consequences:** Consistent, maintainable UI primitives tailored for HireFlow AI.

## ADR-009 — Offline System Font Stack Over `next/font/google`
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Use a clean system UI font stack (`Inter`, `system-ui`, `-apple-system`, `Segoe UI`, `Roboto`, `sans-serif`) in Tailwind instead of build-time `next/font/google` fetching.
- **Rationale:** `next/font/google` failed offline builds (`ENOTFOUND fonts.googleapis.com`) and makes external build-time requests. A system font stack guarantees reproducible, offline-safe, zero-latency builds.
- **Alternatives Considered:** Committing self-hosted font binaries (unnecessary weight for MVP).
- **Consequences:** Builds cleanly inside sandboxed/offline CI environments.

## ADR-010 — Centralized Multi-LLM Router Using `httpx` Adapters (Zero Extra SDK Bloat)
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Implement `GeminiProvider`, `GroqProvider`, `NvidiaProvider`, `OpenAICompatibleProvider`, `MockLLMProvider`, an extensible provider registry (`register_provider`, `register_openai_compatible_provider`), and a centralized `LLMRouter` using `httpx` (already installed) rather than pulling separate heavy vendor SDKs (`google-genai`, `groq`, `openai`).
- **Rationale:** Covers Google Gemini, Groq, NVIDIA NIM, and any future OpenAI-compatible free provider with minimal dependencies, zero cost, strict header-based auth (`x-goog-api-key` for Gemini so keys never sit in URL query strings), unified HTTP 429/quota/timeout error classification, per-task model routing, bounded retry/backoff, explicit fallback chains, and sanitized `ai_runs` persistence.
- **Alternatives Considered:** Installing separate vendor SDKs in every workflow (rejected — vendor lock-in, heavier installs, inconsistent error handling).
- **Consequences:** All future LangChain/LangGraph workflows route exclusively through `backend/app/services/ai_service.py:create_ai_router()`. Live free-tier caveats (Gemini free-tier data usage; NVIDIA non-commercial prototyping rule; dynamic Groq/Gemini RPM/RPD caps) are surfaced directly in `/api/v1/ai/providers` and docs.

## ADR-011 — Direct Google OAuth 2.0 Authorization Code Flow in FastAPI (Over Supabase Auth)
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Implement real Google OAuth 2.0 Authorization Code flow directly inside the FastAPI backend (`/api/v1/auth/google/start`, `/api/v1/auth/google/callback`) using `httpx`, HMAC-signed CSRF `state` tokens, verified `email_verified` claims, and nullable `password_hash` + `auth_provider`/`google_sub` columns on `users`.
- **Rationale:** Keeps a single source of truth in PostgreSQL/SQLAlchemy (`users`, `organizations`, `organization_members`, `invitations`), eliminates duplicate user syncing with a third-party auth SaaS, avoids free-tier MAU/project-pause limits, and guarantees ₹0 operating cost.
- **Alternatives Considered:** Supabase Auth with Google OAuth (adds external vendor dependency, extra env vars, and dual user-sync complexity while our backend already owns JWT + RBAC + tenant isolation; remains an optional future evaluation if hosted auth is ever preferred).
- **Consequences:** Full Google Cloud Console setup steps and redirect URIs are documented in `docs/GOOGLE_OAUTH_SETUP.md`. Blank credentials degrade honestly to a visible setup message — zero fake login.

## ADR-012 — Motion for React (`framer-motion`) with Reduced-Motion Accessibility
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Add `framer-motion` (MIT, zero cost) wrapped globally in `<MotionConfig reducedMotion="user">` with small reusable primitives (`FadeIn`, `RevealSection`, `StaggerGroup`).
- **Rationale:** Delivers polished, subtle Linear/Stripe-caliber entrances, scroll reveals (`viewport={{ once: true, amount: "some" }}`), and tab/accordion transitions while staying lightweight and honoring OS reduced-motion preferences.
- **Alternatives Considered:** CSS-only keyframes (harder to coordinate scroll reveals and shared-element tab indicators). Heavy 3D/parallax libraries (rejected as distracting and bad for mobile perf).
- **Consequences:** Only animate GPU-friendly properties (`transform`, `opacity`).

## ADR-013 — Official Brand Identity Transition to SmartHire (Forest Green + Warm Ivory)
- **Date:** 2026-12-27
- **Status:** Accepted (supersedes prior working name "HireFlow AI" and blue/slate palette for all user-facing surfaces)
- **Decision:** Adopt **SmartHire** (*"Hire Smarter. Grow Faster."*) as the official product name (without appending "AI" to the brand name), geometric architectural **SH monogram** SVGs in `frontend/public/brand/`, and the **Premium Minimal Dark Forest Green (`#173B32`) + Deep Evergreen (`#102B25`) + Warm Ivory (`#F5F1E8`) + Sage (`#A8B8A7`) + restrained Antique Brass (`#B79A62`)** palette. Keep existing directory/repo name (`hireflow-ai/`) intact to avoid breaking tooling or history.
- **Rationale:** Delivers a distinctive, trustworthy, commercially viable B2B SaaS identity that breaks away from generic blue/purple AI templates.
- **Consequences:** Updated `tailwind.config.ts`, `globals.css`, `layout.tsx` (favicon/metadata), `BrandLogo`, `primitives.tsx`, `AppShell`, landing page, auth/onboarding/legal/public-jobs pages, `backend/app/core/config.py` (`app_name`), `.env.example`, `DESIGN_SYSTEM.md`, `UI_UX_AGENT.md`, and `PROJECT_CONTEXT.md`.

## ADR-014 — Modernized Model Defaults, TTL-Cached Discovery & Explicit Per-Task Routing
- **Date:** 2026-12-27
- **Status:** Accepted (extends `ADR-010`)
- **Decision:** Update default candidate models to `gemini-3.8-flash` (with `gemini-helium` documented as paid-standard / lightweight testing), `openai/gpt-oss-20b` (plus `openai/gpt-oss-120b`), and `nvidia/nemotron-3.5-lightning-30b-a3b` (plus `deepseek-ai/deepseek-v4-flash` and `meta/llama-3.3-70b-instruct`); add `ModelDiscoveryService` with thread-safe TTL cache (`GET /api/v1/ai/providers/{provider}/models`); add explicit per-task env vars (`AI_RESUME_EXTRACTION_*`, `AI_JOB_ANALYSIS_*`, `AI_MATCHING_*`, `AI_INTERVIEW_*`, `AI_COMMUNICATION_*`, `AI_ASSISTANT_*`, `AI_ANALYTICS_*`); and raise non-fallback-eligible `AIInvalidModelError` on HTTP `404`/`model_not_found`.
- **Rationale:** Keeps ₹0 `mock` default, eliminates silent model substitution, avoids calling `/models` on every inference request, and documents real free-tier vs. paid pricing honestly (`gemini-helium` is not assumed free).
- **Consequences:** `AI_PROVIDER=mock` remains default; `AI_FALLBACK_PROVIDERS` remains empty unless explicitly configured. Live account `/models` verification runs once optional keys are supplied in local `.env`.

## ADR-015 — Centralized Embedding Adapters (`gemini-embedding-001` & `nvidia/nemotron-3.5-embed-8b`)
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Add `ai_engine/embeddings.py` with `MockEmbeddingProvider` (default, ₹0, deterministic), `GeminiEmbeddingProvider` (`gemini-embedding-001` via REST + `x-goog-api-key` header), `NvidiaEmbeddingProvider` (`nvidia/nemotron-3.5-embed-8b` via OpenAI-compatible `/embeddings`), and pure-Python `cosine_similarity()`. Also upgrade `GeminiProvider.list_models()` to follow `nextPageToken` pagination (`pageSize=200`).
- **Rationale:** Matches the user's selected embedding models without pulling heavy extra SDKs (`langchain-google-genai`, `langchain-nvidia-ai-endpoints`, `numpy`). Live `/models` checks confirmed both `gemini-embedding-001` (found on page 2 of 75 Gemini models!) and `nvidia/nemotron-3.5-embed-8b` are enabled in the user's accounts.
- **Consequences:** Ready for semantic search / RAG / `pgvector` in upcoming milestones while preserving `AI_EMBEDDING_PROVIDER=mock` as the zero-budget default.

## ADR-016 — Recharts for Analytics Visualizations & Privacy-Safe CSV Export
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Add `recharts` (`3.11.3`, MIT, ₹0) for interactive Hiring Funnel, Applications Trend, and Applications-by-Job charts on `/dashboard/analytics`. Implement `GET /api/v1/candidates/export` as an Owner/Admin-only privacy-safe CSV endpoint that omits email, phone, and resume text, neutralizes spreadsheet formula injection (`=`, `+`, `-`, `@`, tab, CR prefixed with `'`), and logs `candidates_exported`.
- **Rationale:** Recharts is React 19 compatible, lightweight when route-split to `/dashboard/analytics` (all other routes stay ~114–120 kB First Load JS), and zero-cost. Privacy-safe CSV export avoids accidental PII exfiltration and Excel formula execution attacks.
- **Alternatives Considered:** Chart.js (imperative canvas wrappers less ergonomic in React), raw SVG bars (harder to make interactive with tooltips/resizing).
- **Consequences:** Analytics dashboard gains genuine interactive charts and real-time `ai_runs` usage metering without forced billing.

## ADR-017 — Baseline Security Hardening, Zero-Redis Rate Limiting & Initial Alembic Schema
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Add `SecurityHeadersMiddleware`, an in-memory `SlidingWindowRateLimiter` on public auth/apply routes (zero Redis dependency, ₹0), explicit CORS method/header allowlists, and a `validate_production_settings()` startup guard rejecting weak/default `JWT_SECRET_KEY` values when `APP_ENV=production`. Fix `backend/alembic.ini` logger `qualname` entries, autogenerate initial migration `5c16300dae80_initial_schema.py` covering all 21 domain tables, and ship non-root Dockerfiles with an optional `full` Compose profile.
- **Rationale:** Hardens the API for staging/free-tier deployment without introducing paid Redis or breaking local SQLite workflows.
- **Alternatives Considered:** Redis-backed `slowapi` (deferred until horizontal multi-replica scaling is needed). Migrating browser auth from `localStorage` to `HttpOnly` cookies + CSRF token (documented as a pre-commercial follow-up in `docs/DEPLOYMENT_GUIDE.md` so cross-origin local dev stays simple).
- **Consequences:** Security headers, rate limiting (`429` + `Retry-After`), production secret safety, and full Alembic `upgrade`/`downgrade`/`upgrade` round-trips are all verified automatically in `pytest`.

## ADR-018 — Phase 7 Automation Stack: LangGraph, Portable JSON Embeddings & Stdlib SMTP
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:**
  1. Adopt `langgraph` (`1.3.6`, MIT, ₹0) for stateful multi-step recruiter agent orchestration (`ai_engine/workflows/agent_graph.py`) with strictly allowlisted, server-scoped backend tools and a mandatory human-confirmation guardrail.
  2. Store job and candidate embedding vectors as portable `JSON` columns (`embedding_vector`, `embedding_model`) computed lazily via `ai_engine/embeddings.py` + pure-Python `cosine_similarity()`.
  3. Use Python stdlib `smtplib` + `email.message.EmailMessage` (`EMAIL_BACKEND=sandbox|smtp`, defaulting to `sandbox`) for 1-click email sending strictly after human approval.
  4. Parameterize Docker host port in `docker-compose.yml` via `${POSTGRES_PORT:-5432}` to avoid conflicts with native Windows PostgreSQL services.
- **Rationale:** Delivers genuine end-to-end automation (autopilot pipeline, bulk triage, multi-step LangGraph agent, semantic talent rediscovery, real email delivery) at ₹0 while keeping SQLite tests and PostgreSQL 16 production schemas unified without requiring `pgvector`, Redis, or paid email SaaS.
- **Alternatives Considered:** Requiring `pgvector` extension immediately (deferred until org candidate pools reach tens of thousands), paid Resend/SendGrid tiers (rejected under ₹0 budget rule).
- **Consequences:** All 49 backend tests run cleanly offline in `mock`/`sandbox` mode with zero warnings; live Gmail SMTP and live Gemini/Groq/NVIDIA models plug in purely via backend `.env`.

## ADR-019 — Per-Workspace Email Sender Identity & Fernet-Encrypted Custom SMTP
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Add `cryptography` (`45.0.7`, Apache-2.0/BSD, ₹0) and store per-organization outbound email settings on `organizations` (`email_sender_name`, `email_reply_to`, `custom_smtp_*`, `custom_smtp_password_encrypted`; Alembic migration `d1e2f3a4b5c6`). Encrypt custom SMTP passwords at rest via Fernet (`backend/app/core/crypto.py`, optional `SMTP_ENCRYPTION_KEY` env var with deterministic dev/test derivation from `JWT_SECRET_KEY`). Resolve outbound config in priority order: `custom_smtp` → `platform_smtp` (with workspace display name + `Reply-To`) → `sandbox`.
- **Rationale:** Real B2B SaaS customers do not want emails sent solely from a shared platform address, and email providers reject spoofed `From:` headers (SPF/DKIM/DMARC). Combining custom display name + `Reply-To` with optional encrypted per-workspace SMTP solves exact-sender delivery at ₹0 without requiring DNS verification or restricted Google `gmail.send` OAuth scope verification.
- **Alternatives Considered:** Sending with arbitrary spoofed `From:` headers (rejected — fails SPF/DKIM/DMARC and lands in spam), paid transactional providers (rejected under ₹0 constraint), Gmail `gmail.send` OAuth scope (deferred — restricted scope requires Google verification for public users).
- **Consequences:** Passwords are never returned by APIs (only `custom_smtp_password_set: bool`), never logged, and cleared explicitly via `clear_custom_smtp_password=True`. Live `POST /api/v1/organizations/current/email/test` lets Owners/Admins verify credentials before emailing candidates.

## ADR-020 — Owner/Admin-Only SMTP Read Redaction & Deployment Host SMTP Constraint
- **Date:** 2026-12-27
- **Status:** Accepted (extends `ADR-019`)
- **Decision:** Enforce `OrganizationSummary.for_role(org, role)` across `/organizations/current` and `AuthService.build_context()` so `recruiter` and `interviewer` roles cannot view custom SMTP host, username, from email, or password-set metadata (and hide those inputs entirely on `/dashboard/settings`), in addition to existing `403` write guards. Record that **Render Free Web Services block outbound SMTP ports `465` and `587`**, making **AWS EC2 Free Tier** the required zero-cost target for live Custom SMTP (or HTTPS email APIs like Resend if hosting backend on Render Free).
- **Rationale:** Even non-password SMTP metadata (`host`, `username`, `from_email`) belongs strictly to workspace Owners/Admins, and discovering Render Free's SMTP port block before deployment avoids hours of debugging hanging `TimeoutError` sends.
- **Consequences:** Verified by `test_custom_smtp_restricted_to_owner_and_admin_only` (`51/51` pytest passing, 0 warnings). Deployment choice (Vercel + Render Free w/ sandbox/Resend vs. Vercel + AWS EC2 Docker w/ live Custom SMTP) is the exact next session decision.

## ADR-021 — Production Deployment Architecture: Vercel + AWS EC2 Free Tier (Docker Compose + Caddy)
- **Date:** 2026-12-27
- **Status:** Accepted
- **Decision:** Deploy the frontend on **Vercel** (`frontend/vercel.json`, Root Directory = `frontend`) and the backend + PostgreSQL 16 on **AWS EC2 Free Tier** (`docker-compose.prod.yml` + `Caddyfile`) with only Caddy publishing ports `80`/`443` and outbound SMTP ports `587`/`465` open for live per-workspace Custom SMTP. Keep uploaded resumes in a persistent Docker volume (`smarthire_uploads:/app/backend/storage`), exclude `.env`/secrets/caches via root `.dockerignore`, run `uvicorn --proxy-headers` strictly behind the private Docker network, and fix backend packaging (`pyproject.toml` `[build-system]`, `packages.find = ["app*"]`, runtime `httpx`, plus `langgraph` in `requirements.txt`).
- **Rationale:** Render Free blocks outbound SMTP ports `465`/`587` and wipes local disk uploads on restart. Running Postgres 16 + FastAPI + Caddy on one EC2 Free Tier instance gives automatic Let's Encrypt TLS, persistent resume storage, zero cold starts, full Custom SMTP compatibility, and minimal vendor sprawl (₹0 target with mandatory AWS Budgets alert).
- **Alternatives Considered:** Render Free + Neon Free (blocks SMTP ports `465`/`587`, requires paid or HTTPS email API workarounds), Nginx + Certbot (more moving parts than Caddy automatic TLS).
- **Consequences:** `docker compose -f docker-compose.prod.yml config --quiet` passes cleanly. User must launch the EC2 instance, set an AWS Budgets alert, configure DNS + server `.env`, and import `frontend/` into Vercel (see `docs/DEPLOYMENT_GUIDE.md`).

## ADR-022 — Soft Forest Neumorphism Design System, Dual Theme & Command Palette
- **Date:** 2026-12-31
- **Status:** Accepted (extends `ADR-009` and `ADR-013`)
- **Decision:** Upgrade the frontend UI across all 21 routes to the **Soft Forest Neumorphism** design system (`frontend/styles/design-tokens.css` + CSS-variable-backed `tailwind.config.ts` with `darkMode: "class"`), adding Light (`#EAEFE8`) and Dark (`#202C27`) theme persistence (`localStorage: smarthire_theme` + anti-flash script), **Plus Jakarta Sans** via non-blocking `<link>` in `layout.tsx` (preserving offline `next build` safety per `ADR-009`), expanded Soft UI primitives (`Button` variants, `Card` variants, `Dialog`, `Skeleton`, `DataTableContainer`), and a keyboard-accessible `Ctrl/Cmd + K` `CommandPalette`.
- **Rationale:** Gives SmartHire a distinctive, cohesive, tactile B2B SaaS identity with zero extra npm dependencies, zero backend/schema changes, and full accessibility/contrast in both Light and Dark themes.
- **Alternatives Considered:** `next/font/google` (rejected — breaks offline sandbox builds), installing `next-themes` / `@radix-ui/react-dialog` (unnecessary bloat when a lightweight React context + accessible `Dialog` covers the requirement cleanly).
- **Consequences:** All 24/24 static routes build cleanly (`next@15.5.31`) with 0 TypeScript errors and zero added dependencies. Legacy hex classes inside sub-pages inherit dark-mode contrast overrides in `globals.css` while newer/upgraded views use semantic tokens directly.
