# Changelog — SmartHire

All notable verified changes to SmartHire are documented chronologically.

---

## [0.1.0-foundation] — 2026-12-27

### Added
- **Permanent Memory & Documentation System:** `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `README.md`, `docs/{PRD,SYSTEM_ARCHITECTURE,DATABASE_SCHEMA,API_DOCUMENTATION,AI_AGENT_DESIGN,SECURITY_PRIVACY,DEVELOPMENT_ROADMAP,PROJECT_PROGRESS,DECISIONS,DESIGN_SYSTEM,GOOGLE_OAUTH_SETUP,CURRENT_TASK,CHANGELOG}.md`, `docs/agents/UI_UX_AGENT.md`, and `docs/session-logs/001-foundation-multi-llm-smarthire.md`.
- **Centralized Multi-LLM Layer (`ai_engine/`):** `LLMRouter`, `AITask` per-task routing, `AIRouterConfig`, typed error hierarchy (`AIRateLimitError`, `AIQuotaExhaustedError`, `AIProviderUnavailableError`, `AIInvalidOutputError`, `AIConfigurationError`), `MockLLMProvider`, `OpenAICompatibleProvider`, `GeminiProvider` (REST + `x-goog-api-key` header), `GroqProvider`, `NvidiaProvider`, and extensible registry (`register_provider`, `register_openai_compatible_provider`).
- **Backend Modular Monolith (`backend/`):** FastAPI `/api/v1` API, SQLAlchemy 2.x (10 tenant-owned/core entities, zero protected-trait columns), Alembic setup, bcrypt + PyJWT security, RBAC (`owner`, `admin`, `recruiter`, `interviewer`) with last-owner protection, audit logs, and sanitized `ai_runs` persistence.
- **Endpoints Implemented:** `/health`, `/auth/{config,register,login,google/start,google/callback,onboarding/me,onboarding/organization,onboarding/accept-invite,me,logout}`, `/organizations/current`, `/members`, `/members/{id}/role`, `/members/invitations`, `/jobs`, `/jobs/{id}`, `/jobs/{id}/status`, `/public/jobs`, `/public/jobs/{id}`, `/candidates`, `/candidates/{id}`, `/applications`, `/applications/{id}/stage`, `/applications/{id}/notes`, `/ai/providers`, `/ai/runs`, `/analytics/overview`, `/audit/logs`.
- **Google OAuth 2.0 & Onboarding:** Real authorization-code flow with HMAC-signed CSRF `state`, `email_verified` enforcement, first-time `/onboarding` (create org or accept invite token), and returning-user `/dashboard` redirect.
- **Frontend (`frontend/`):** Next.js 15 App Router, React 19, TypeScript strict, Tailwind CSS, `framer-motion` (`reducedMotion="user"`), 11-section public landing page (`/`), interactive 3-tab `ProductPreview`, `/jobs`, `/privacy`, `/terms`, `/login`, `/register`, `/auth/callback`, `/onboarding`, Deep Evergreen sidebar `AppShell` (Quick Actions, audit Notifications popover, Profile menu, Logout → `/`), and connected workspace pages (`/dashboard`, `/jobs`, `/candidates`, `/applications`, `/analytics`, `/team`, `/settings`).
- **SmartHire Brand Identity (`ADR-013`):** 7 geometric **SH monogram** vector SVGs under `frontend/public/brand/` and official Forest Green (`#173B32`), Deep Evergreen (`#102B25`), Warm Ivory (`#F5F1E8`), Sage (`#A8B8A7`), and restrained Antique Brass (`#B79A62`) palette tokens.
- **Synthetic Seed & Automated Tests:** `scripts/seed_dev.py` (strictly synthetic Indian SMB data) and 18 passing backend tests covering auth, cross-tenant isolation, RBAC, jobs/candidates/pipeline/analytics, multi-LLM routing/retry/fallback, and Google OAuth/onboarding.

### Fixed / Security Hygiene
- Upgraded `frontend` `next` from `15.5.0` → **`15.5.31`** to clear the `CVE-2025-66478` deprecation notice; re-verified 21/21 static route production build and all 18 backend tests.
- Completed secret/env scan (zero leaked keys or `.env` files); baseline commit `d437472` already present on `master`.

### Changed
- Synchronized all 9 permanent memory files (`PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `docs/{PROJECT_PROGRESS,CURRENT_TASK,DEVELOPMENT_ROADMAP,DECISIONS,CHANGELOG}.md`, `docs/session-logs/002-memory-system-hardening.md`) for full Antigravity & OpenCode compatibility; added explicit phase dependencies to roadmap.
- Transitioned official user-facing product name from working title "HireFlow AI" to **SmartHire** (*"Hire Smarter. Grow Faster."*) per `ADR-013`; preserved existing repository directory (`hireflow-ai/`) and historical docs.
- Switched from `next/font/google` to an offline-safe system font stack (`ADR-009`) for deterministic offline builds.
