# Current Task — SmartHire

> **Last Updated:** 2026-12-27
> **Active Branch:** `master` (no commits yet — all files currently untracked)
> **Session Status:** State restored & memory system completed; awaiting confirmation before starting next milestone.

---

## Active Task

**None in execution yet.** Recommended next milestone (pending user confirmation):

1. **Pre-Phase 2 Hygiene (Quick):**
   - Commit the verified Phase 0 + Phase 1 + Multi-LLM + SmartHire Brand baseline to Git (`master`).
   - Upgrade `next` past `15.5.0` to a patched `15.5.x` release to clear the `CVE-2025-66478` deprecation notice.
2. **Phase 2 — Resume Intelligence (Release 1 Core):**
   - Add `StorageBackend` abstraction + secure PDF/DOCX validation (extension, MIME, size, magic bytes, generated UUID keys).
   - Add DB models + Alembic migration: `resume_files`, `candidate_skills`, `candidate_experiences`, `candidate_education`, `matching_runs`, `matching_evidence`.
   - Implement local text extraction (`pypdf` / `python-docx`).
   - Implement structured resume parsing & explainable requirement-by-requirement matching routed through `backend/app/services/ai_service.py:create_ai_router()`.
   - Add public job detail + candidate application form with explicit consent capture.
   - Connect `/dashboard/resumes` to real backend endpoints + add upload security & mocked-AI tests.

## Files Created / Reconciled in This Session

- `docs/CURRENT_TASK.md`, `docs/CHANGELOG.md`, `docs/session-logs/001-foundation-multi-llm-smarthire.md` (established)
- `docs/session-logs/002-memory-system-hardening.md` (created sequentially)
- `PROJECT_CONTEXT.md`, `GEMINI.md`, `AGENTS.md`, `docs/DECISIONS.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/PROJECT_PROGRESS.md` (synchronized SmartHire headers, memory links, and phase dependencies)

## Outstanding Issues / Blockers

- **CVE-2025-66478:** `frontend/package.json` currently resolves `next@15.5.0` (flagged deprecated by `pnpm`). Patch before public deployment.
- **No Alembic revision yet:** `backend/alembic/versions/` is empty; initial migration should be generated and tested against PostgreSQL 16 (`docker compose up -d postgres`).
- **Live Google OAuth unconfigured locally:** Requires user's free Google Cloud Console credentials in `.env` (`docs/GOOGLE_OAUTH_SETUP.md`).
- **No Git commits yet:** Repository has zero commits on `master`.
- **Non-blocking warning:** `fastapi.testclient` logs a `StarletteDeprecationWarning` (`httpx` vs `httpx2`).
- **Not yet run:** Visual browser inspection across responsive viewports (`375px`–`1440px`) and Playwright E2E tests.

## Exact Next Action

Confirm whether to **(A)** patch `next` + create the initial Git commit first, or **(B)** jump directly into **Phase 2: Resume Intelligence** (starting with secure PDF/DOCX storage, text extraction, and database models).
