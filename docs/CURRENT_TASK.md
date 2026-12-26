# Current Task — SmartHire

> **Last Updated:** 2026-12-27
> **Active Branch:** `master` (HEAD `44d0af6` + uncommitted Phase 5 implementation)
> **Session Status:** Phase 5 — Analytics & SaaS Readiness complete & verified (`37/37` backend tests, `0` ruff errors, `tsc --noEmit` 0 errors, `23/23` Next.js 15.5.31 static routes).

---

## Completed in This Task (Phase 5)
- Installed `recharts` (`3.11.3`, MIT, recorded in `ADR-016`).
- Added `GET /api/v1/analytics/detailed` (funnel conversion, time-in-stage, time-to-hire, daily trend, top jobs, `ai_runs` usage metering) and upgraded `/dashboard/analytics` with interactive Recharts visualizations.
- Added member deactivation/reactivation and invitation revoke endpoints + upgraded `/dashboard/team` to SmartHire palette.
- Added advanced candidate filtering (`location`, `min_experience`, `max_experience`, `skill`, `consent_only`) and Owner/Admin privacy-safe CSV export (`GET /api/v1/candidates/export`) + upgraded `/dashboard/candidates` to SmartHire palette.
- Added `OnboardingRecord` model, `/api/v1/onboarding-records`, and `/dashboard/onboarding` workspace (`AppShell` nav item).
- Added `backend/tests/test_phase5_analytics_saas.py` (`37/37` passing).

## Outstanding Issues / Notes
- `StarletteDeprecationWarning` about `httpx` vs `httpx2` in `TestClient` (non-blocking).
- Initial Alembic migration revision against live PostgreSQL 16 still pending (Docker daemon offline in sandbox; SQLite auto-creates new tables in `APP_ENV=development`).
- `pnpm add recharts` emitted a non-blocking ignored-build-scripts warning for `sharp`.

## Exact Next Action
1. Review and commit Phase 5 changes on `master`.
2. Proceed to **Phase 6: Testing, Hardening & Free-Tier Deployment** (PostgreSQL 16 + Alembic migration, Playwright E2E tests, cookie/CSRF/rate-limit hardening, security audit, ₹0 hosting options evaluation).
