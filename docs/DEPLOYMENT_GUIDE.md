# Deployment Guide — SmartHire (₹0 Free-Tier Evaluation)

> **Budget Rule:** ₹0 development and initial hosting target. Always re-check current vendor pricing/terms before enabling any account feature, and **never attach paid billing automatically**.

---

## 1. Local Docker Deployment

PostgreSQL 16 only (recommended for local dev):
```powershell
docker compose up -d postgres
```

Full containerized stack (`postgres` + `backend` + `frontend`):
```powershell
docker compose --profile full up --build
```
*(Backend runs `alembic upgrade head` automatically on boot via `backend/Dockerfile`.)*

---

## 2. Free-Tier Cloud Hosting Evaluation (Zero-Budget Options)

| Layer | Candidate Free Tier | Key Caveats to Verify |
|---|---|---|
| **Frontend (Next.js)** | **Vercel Hobby** (free) or **Cloudflare Pages** (free) | Check current Hobby non-commercial/personal terms before launching a paid commercial SaaS. Set `NEXT_PUBLIC_API_BASE_URL` to your deployed backend `/api/v1`. |
| **Backend (FastAPI)** | **Render Free Web Service** or **Koyeb Free** | Free web services sleep after inactivity (cold-start latency ~30–60s). Ephemeral disk resets uploaded resumes on restart — swap `StorageBackend` to free object storage (e.g. Cloudflare R2 free tier) before storing real files. |
| **Database (PostgreSQL 16)** | **Neon Free** or **Supabase Free Postgres** | Verify current storage/compute caps and idle-pause behavior. Use pooled connection string with `DATABASE_URL=postgresql+psycopg://...`. |
| **AI Providers** | **Mock (default)**, **Groq Free Tier**, **Gemini Free Tier**, **NVIDIA NIM** | Keep `AI_PROVIDER=mock` until data-privacy policies are reviewed. Do not put real candidate PII through free endpoints that allow model training. Note `gemini-helium` is paid-standard beyond lightweight checks. |

---

## 3. Production Environment Checklist

Set these on your backend host (**never** in `frontend/`):

- `APP_ENV=production` *(activates strict JWT secret guard + HSTS header + disables `create_all`)*
- `JWT_SECRET_KEY=<64-char random secret>` *(startup refuses dev placeholder or `<32` chars)*
- `DATABASE_URL=postgresql+psycopg://...`
- `CORS_ORIGINS=https://<your-frontend-domain>`
- `FRONTEND_URL=https://<your-frontend-domain>`
- `AI_PROVIDER=mock` *(or explicitly verified free-tier provider)*
- `RATE_LIMIT_ENABLED=true`
- *(Optional Google OAuth)* `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI=https://<your-backend-domain>/api/v1/auth/google/callback`

Run migrations:
```powershell
cd backend
alembic upgrade head
```

---

## 4. Security Hardening Notes

- **Implemented in Phase 6:**
  - Security headers middleware (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`, `HSTS` in production).
  - Sliding-window rate limiting on `/auth/login`, `/auth/register`, `/auth/google/start`, and `/public/jobs/{id}/apply` (`429` + `Retry-After`).
  - Strict CORS allowlist (no wildcard methods/headers).
  - Production startup refusal for weak/default `JWT_SECRET_KEY`.
  - Non-root Docker runtime users (`smarthire`, `nextjs`).
  - Initial Alembic migration (`5c16300dae80_initial_schema.py`) verified on `upgrade head` → `downgrade base` → `upgrade head`.
- **Follow-up before real commercial launch:**
  - Migrate JWT storage from browser `localStorage` to `HttpOnly; Secure; SameSite=Lax` cookies with CSRF double-submit token.
  - Run `alembic upgrade head` and full `pytest` suite against live PostgreSQL 16.
  - Replace local disk `StorageBackend` with encrypted private object storage + signed download URLs.
  - Add Playwright E2E browser smoke suite in CI.
