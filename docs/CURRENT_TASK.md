# Current Task — SmartHire

> **Last Updated:** 2026-12-27
> **Active Branch:** `master` (HEAD `e695321`, clean working tree prior to handover doc edits)
> **Database Head:** Live Docker PostgreSQL 16.16 at **`d1e2f3a4b5c6 (head)`** (`127.0.0.1:5439`, 22 tables)

---

## Last Completed Milestone
**Phase 7 — AI Automation & Autopilot Upgrades (All 5/5 Items Complete & Verified):**
1. Event-Driven Autopilot Pipeline (`AutopilotService`, `organizations.autopilot_enabled`)
2. Bulk Resume Upload & Triage Queue (`BulkTriageService`, `POST /api/v1/resumes/bulk-upload`)
3. Real Multi-Step LangGraph Recruiter Agent (`langgraph 1.3.6`, `ai_engine/workflows/agent_graph.py`)
4. Semantic Talent Rediscovery (`TalentRediscoveryService`, `GET /api/v1/jobs/{job_id}/rediscover-candidates`)
5. One-Click Real Email Sending (`EmailService`, `EMAIL_BACKEND=sandbox|smtp`, `POST /api/v1/communications/{id}/send`, `docs/SMTP_SETUP_GUIDE.md`)

## Current Task
**Per-Workspace Sender Name, Reply-To & Encrypted Custom SMTP (`ADR-019`) + AppShell / Comms UX Fixes**

## Current Task Status
**Complete & Verified** — live PostgreSQL 16 migrated to `d1e2f3a4b5c6 (head)`.

## Completed Subtasks
- Built `backend/app/core/crypto.py` (Fernet) and installed `cryptography==45.0.7`.
- Added 9 per-org email/SMTP columns + Alembic migration `d1e2f3a4b5c6` (applied live on PostgreSQL 16).
- Upgraded `email_service.py` (`custom_smtp` → `platform_smtp` with org name + `Reply-To` → `sandbox`, port `465` SSL support).
- Added `POST /api/v1/organizations/current/email/test`, org-aware `GET /api/v1/communications/email-config`, and zero-leak `custom_smtp_password_set` boolean on `OrganizationSummary`.
- Upgraded `/dashboard/settings` (full Sender Identity, Custom SMTP, Clear Password, Send Test Email) and `/dashboard/communications` (`Save & Approve` fix + org-aware sender banner).
- Fixed sidebar invisible scrollbar, `h-16` navbar alignment, collapsible desktop icon rail, removed `P2–P5` badges, and added `/dashboard/how-to-use` HR guide page.
- Verified `ruff` (`0` errors), `pytest` (`50 passed, 0 warnings in 42.34s`), and frontend `tsc --noEmit` (`0` errors).
- Logged `docs/session-logs/019-workspace-custom-smtp-and-ui-polish.md`.

## Incomplete Subtasks (Intentionally Deferred / Open)
- **Live manual QA in browser:** User just finished setting Gmail App Password and asked for run commands; live SMTP send test + browser walkthrough of Phase 7 features not yet confirmed back.
- **Playwright E2E browser smoke suite:** Not yet implemented.
- **Cookie + CSRF auth hardening:** JWT currently stored in `localStorage`; pre-commercial target is `HttpOnly; Secure; SameSite=Lax` cookies + CSRF token.
- **Encrypted object storage:** Local disk `StorageBackend` should be swapped to free encrypted object storage (e.g., Cloudflare R2) before real production uploads.
- **Online dependency security audit:** `pnpm audit` / `pip-audit` not yet run (offline sandbox).
- **Live AI inference QA:** `AI_PROVIDER=mock` remains default in `.env` / code; live quality check with `groq` / `gemini` / `nvidia` pending user testing.

## Files Modified (During Handover + This Session)
- `backend/app/services/candidate_service.py`
- `backend/tests/test_phase7_autopilot.py`
- `backend/tests/test_phase4_automation.py`
- `docs/CURRENT_TASK.md`
- `docs/PROJECT_PROGRESS.md`
- `docs/CHANGELOG.md`
- `docs/DECISIONS.md` (`ADR-018` from prior handover)
- `docs/API_DOCUMENTATION.md` (from prior handover)
- `docs/session-logs/017-session-close-handover.md` (from prior handover)
- `docs/session-logs/018-candidate-create-autopilot-fix.md`

*(All earlier application code through Phase 7 Item #5, SMTP guide, and UI fixes was already committed in `e695321`.)*

## Tests Performed (Actual Results)
| Check | Command | Result |
|---|---|---|
| Ruff lint | `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts` | **PASS** — `0` errors |
| Full pytest suite | `backend\.venv\Scripts\pytest.exe backend -v` | **PASS** — **49 passed, 0 warnings in 44.77s** |
| Alembic heads | `alembic heads` (from `backend/`) | **PASS** — `c9d0e1f2a3b4 (head)` |
| Frontend TypeScript strict check | Not re-run (backend/docs-only changes; last PASS `0` errors at handover) | *Skipped (no frontend edits)* |
| Frontend production build | Verified prior at commit `e695321` | **PASS** — `23/23` static routes *(not re-run)* |

## Known Issues
1. **7 tracked synthetic `.docx` files under `storage/`:** Committed in `83ec5bb`, `44d0af6`, and `3fe4662` before `storage/` was added to `.gitignore`. Consider `git rm -r --cached storage/` during repo hygiene cleanup.
2. **Next.js dev overlay `"1 Issue"` badge:** Seen in an earlier user screenshot on `localhost:3000`; root cause not yet inspected in browser devtools.
3. **Windows host port conflicts:** Ports `5432` and `5433` are occupied on this host; Docker PostgreSQL runs on **`127.0.0.1:5439`** (`POSTGRES_PORT=5439`).
4. **Windows sandbox / PowerShell quirks:** Use `npm.cmd`/`pnpm.cmd` (not `.ps1`), avoid `&&` in PowerShell 5.1, and do not run `next build` simultaneously while `next dev` is actively modifying `.next/`.
5. **No live SMTP send test confirmed yet:** Mocked `smtplib` tests pass; real Gmail App Password inbox delivery awaits user's manual test after restarting `uvicorn`.
6. **Docker daemon unreachable in sandbox:** `docker ps` exited with code `1` (no containers listed in this session).

## Exact Next Action
1. Review and commit the pending handover docs + this Autopilot parity fix (`docs/`, `backend/`).
2. Run SmartHire locally (Postgres on `5439`, `uvicorn` on `8000`, `pnpm.cmd --dir frontend dev` on `3000`) and complete **manual end-to-end QA**:
   - Confirm `/dashboard/communications` shows **`Live SMTP enabled (...)`** and test sending an approved draft to your own inbox.
   - Inspect and report the Next.js dev overlay `"1 Issue"` message if it still appears.
   - Smoke-test Bulk Upload (`/dashboard/resumes`), Autopilot Kanban (`/dashboard/applications`), LangGraph trace (`/dashboard/assistant`), and Rediscover Talent (`/dashboard/jobs`).
3. **Next code task (pre-commercial hardening):** Choose one milestone from `docs/TODO.md` — Playwright E2E browser smoke suite, `HttpOnly` cookie + CSRF migration, or optional cleanup of tracked `storage/*.docx` files.

## Relevant Dependencies
- **Runtime:** Python `3.12.6` (`backend/.venv`), `uv`, Node `24.11.1`, `pnpm.cmd 10.17.1`, Docker Desktop `29.6.2` (`postgres:16-alpine` running on `127.0.0.1:5439`).
- **Key Added Packages:** `recharts 3.11.3` (frontend), `langgraph 1.3.6` (backend, pulls `httpx2`).
- **Secrets (local `.env` only, never commit):** Gemini/Groq/NVIDIA API keys, Google OAuth client ID/secret, Gmail SMTP App Password, PostgreSQL `DATABASE_URL` on port `5439`.
