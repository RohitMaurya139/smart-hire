# Current Task — SmartHire

> **Last Updated:** 2026-12-27
> **Active Branch:** `master` (baseline commit `d437472` + pre-Phase 2 hygiene commit)
> **Session Status:** Pre-Phase 2 hygiene complete & verified. Ready to begin **Phase 2: Resume Intelligence**.

---

## Active Task

**Phase 2 — Resume Intelligence (Release 1 Core)** *(ready to start upon confirmation)*:

- Add `StorageBackend` abstraction + strict PDF/DOCX validation (extension, MIME, size, magic bytes, generated UUID keys).
- Add DB models + initial Alembic migration: `resume_files`, `candidate_skills`, `candidate_experiences`, `candidate_education`, `matching_runs`, `matching_evidence`.
- Implement local text extraction (`pypdf` / `python-docx`).
- Implement structured resume parsing & explainable requirement-by-requirement matching routed through `backend/app/services/ai_service.py:create_ai_router()`.
- Add public job detail + candidate application form with explicit consent capture.
- Connect `/dashboard/resumes` to real backend endpoints + add upload security & mocked-AI tests.

## Files Created / Reconciled in This Session

- `frontend/package.json` & `frontend/pnpm-lock.yaml` (`next` upgraded `15.5.0` → `15.5.31`)
- `docs/session-logs/003-pre-phase2-hygiene.md`
- `docs/CURRENT_TASK.md`, `docs/PROJECT_PROGRESS.md`, `docs/CHANGELOG.md`

## Outstanding Issues / Blockers

- **No Alembic revision yet:** `backend/alembic/versions/` is empty; generate initial migration in Phase 2 and verify against PostgreSQL 16 (`docker compose up -d postgres`).
- **Live Google OAuth unconfigured locally:** Requires user's free Google Cloud Console credentials in `.env` (`docs/GOOGLE_OAUTH_SETUP.md`).
- **Non-blocking warning:** `fastapi.testclient` logs a `StarletteDeprecationWarning` (`httpx` vs `httpx2`).
- **Not yet run:** Visual browser inspection across responsive viewports (`375px`–`1440px`) and Playwright E2E tests.

## Exact Next Action

Start **Phase 2: Resume Intelligence** (Milestone 1: `StorageBackend`, safe PDF/DOCX validator, local text extractor, DB models for resumes/matching, and security unit tests).
