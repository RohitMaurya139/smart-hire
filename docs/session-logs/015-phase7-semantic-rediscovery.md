# Session Log 015 — Phase 7 Item #4: Semantic Talent Rediscovery (Embeddings)

- **Date:** 2026-12-27
- **Scope:** Implement Phase 7 Item #4 — connect `ai_engine/embeddings.py` to cache bias-free job & candidate vectors and resurface relevant unlinked past candidates per job.

---

## Work Completed

1. **Schema & Live Migration**
   - Added portable JSON `embedding_vector` and `embedding_model` columns to `Job` and `Candidate` in `backend/app/models/entities.py`.
   - Created `backend/alembic/versions/b8c9d0e1f2a3_add_embedding_columns.py` and applied it live to Docker PostgreSQL 16.16 (`a7b8c9d0e1f2 → b8c9d0e1f2a3`).

2. **Semantic Talent Rediscovery Service & Endpoint**
   - Created `backend/app/services/talent_rediscovery_service.py`:
     - Reuses `get_embedding_provider()` (`mock` default = ₹0, `gemini-embedding-001`, `nvidia/nemotron-3.5-embed-8b`) and pure-Python `cosine_similarity()`.
     - Uses strictly bias-free, PII-minimized text (role title, skills, summary — zero email/phone/protected traits).
     - Lazily embeds & caches vectors per model tag; excludes candidates already applied to the target job.
     - Computes transparent `shared_skills` overlap and logs `talent_rediscovery_run`.
   - Mounted `GET /api/v1/jobs/{job_id}/rediscover-candidates` in `backend/app/api/v1/jobs.py`.

3. **Frontend UI (`frontend/app/dashboard/jobs/page.tsx`)**
   - Added **Rediscover Talent** button on each job card expanding a **Rediscovered Past Candidates** panel with similarity %, shared skill badges, and 1-click **Invite to Job** (`POST /api/v1/applications`, triggering Autopilot!).

4. **Tests**
   - Added `backend/tests/test_phase7_rediscovery.py` verifying exclusion of already-applied candidates, ranking accuracy, `shared_skills`, audit logging, and cross-tenant `404` isolation.

---

## Verification Results

| Check | Command | Result |
|---|---|---|
| Ruff lint | `backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts` | **PASS** — 0 errors |
| Live PostgreSQL 16 migration | `alembic upgrade head` (`a7b8c9d0e1f2 → b8c9d0e1f2a3`) | **PASS** |
| Pytest suite | `backend\.venv\Scripts\pytest.exe backend -v` | **PASS** — **47 passed, 0 warnings in 33.63s** |
| Frontend typecheck & build | `pnpm.cmd --dir frontend run typecheck; pnpm.cmd --dir frontend run build` | **PASS** — 0 errors, **23/23 static routes** |

---

## Next Step
- **Phase 7 Item #5 — One-Click Real Email Sending (Free SMTP or Gmail App Password)** (see `docs/TODO.md`).
- Suggested commit message: `feat: implement phase 7 semantic talent rediscovery with cached embeddings and live migration`
