# SmartHire — Automation Upgrades To-Do List (Phase 7)

> **Status:** Saved backlog — ready to implement incrementally in the exact order below.
> **Principle:** *Automate 90% of preparation automatically on every event — keep the 1-click "Approve" with the human.*
> **Budget Constraint:** ₹0 target (use `mock` default in tests; free-tier providers & free SMTP/Gmail App Password only when configured).

---

## Implementation Order

### 1. Event-Driven Autopilot Pipeline *(Complete & Verified)*
- [x] **Public Apply (`/public/jobs/{job_id}/apply`)**: auto-extract → auto-parse → **auto-run explainable matching** against job requirements → **auto-queue editable `application_confirmation` email draft** (keeps internal match coverage private from public applicants).
- [x] **Stage → `interview`**: auto-create draft interview round → auto-generate gap-grounded interview questions (`is_approved=false`) → auto-queue `interview_invitation` email draft (idempotent).
- [x] **Stage → `selected`**: auto-initialize `OnboardingRecord` checklist + internal offer summary draft + warm follow-up draft.
- [x] **Stage → `shortlisted` / `rejected`**: auto-queue polite editable `status_update` communication draft (never auto-sent; human approves).
- [x] Surface clear autopilot summary toast on `/dashboard/applications` showing exact actions completed on each stage move.
- [x] Per-org toggle in `/dashboard/settings` (`autopilot_enabled`, default `true`, Alembic migration `a7b8c9d0e1f2`).

### 2. Bulk Resume Upload & Triage Queue *(Complete & Verified)*
- [x] Multi-file drag-and-drop upload (`POST /api/v1/resumes/bulk-upload`) accepting up to 50 PDF/DOCX files tied to a target job.
- [x] Batch validate, extract text, parse via `LLMRouter`, and match against the job's structured requirements with per-file status (`completed`, `needs_review`, `failed`).
- [x] Unified evidence-based triage review table sorted by deterministic coverage % with 1-click **Shortlist / Interview** human approval controls (triggering Autopilot feedback toast).
- [x] Handle partial failures gracefully (corrupt/invalid files never abort the rest of the batch).

### 3. Real Multi-Step LangGraph Recruiter Agent *(Complete & Verified)*
- [x] Installed `langgraph` (`1.3.6`, MIT, ₹0) and added to `backend/pyproject.toml`.
- [x] Added explicit allowlisted backend tools strictly scoped by `organization_id` + RBAC:
  - `get_pipeline_summary`, `search_candidates`, `get_matching_evidence`, `draft_interview_pack`, `draft_communication`.
- [x] Built stateful **LangGraph** `StateGraph` (`ai_engine/workflows/agent_graph.py`) chaining guardrail → search → evidence → draft preparation → grounded synthesis in a single prompt.
- [x] Enforced mandatory human confirmation gate before any reject/hire/delete/send action; rendered live **LangGraph Execution Trace** on `/dashboard/assistant`.
- [x] Full compatibility with `AI_PROVIDER=mock` (`46/46` tests passing, 0 warnings).

### 4. Semantic Talent Rediscovery (Embeddings) *(Complete & Verified)*
- [x] Wired existing `ai_engine/embeddings.py` (`gemini-embedding-001`, `nvidia/nemotron-3.5-embed-8b`, `mock` default) to generate and lazily cache bias-free, PII-minimized JSON vectors on `jobs` & `candidates` (Alembic migration `b8c9d0e1f2a3`, applied live on PostgreSQL 16.16!).
- [x] Added `GET /api/v1/jobs/{job_id}/rediscover-candidates` surfacing relevant unlinked past candidates via cosine similarity + transparent `shared_skills`.
- [x] Added **"Rediscover Talent"** panel on `/dashboard/jobs` with similarity %, shared skills, and 1-click **Invite to Job** human approval button.

### 5. One-Click Real Email Sending (Free SMTP or Gmail App Password) *(Complete & Verified)*
- [x] Added backend-only SMTP settings to `.env.example` & `config.py` (`EMAIL_BACKEND=sandbox|smtp`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_FROM_NAME`, `SMTP_USE_TLS`).
- [x] Default strictly to `EMAIL_BACKEND=sandbox` (and forced inside `conftest.py`) so tests and keyless dev never send real emails.
- [x] Added **1-click `Send Email (SMTP)` / `Send (Sandbox)`** flow on `/dashboard/communications` (`POST /api/v1/communications/{id}/send`, strict `409` human approval gate) using Python stdlib `smtplib` + `email.message.EmailMessage` (`backend/app/services/email_service.py`, zero paid SDKs).
- [x] Added `GET /api/v1/communications/email-config` (never exposes credentials) and `communications.delivery_error` column (Alembic migration `c9d0e1f2a3b4`, applied live on PostgreSQL 16.16).
- [x] Records real delivery status (`sent` vs `sent_sandbox` vs `failed`) and sanitized error summary in DB + `activity_logs` (never logs SMTP passwords or email bodies).

---

## Previously Noted Pre-Commercial Follow-Ups
- [ ] Playwright E2E browser smoke suite.
- [ ] Migrate JWT from `localStorage` to `HttpOnly; Secure; SameSite=Lax` cookies + CSRF token.
- [ ] Swap local disk `StorageBackend` to free encrypted object storage (e.g. Cloudflare R2) before real production uploads.
- [ ] Online dependency security audit (`pnpm audit`, `pip-audit`).
