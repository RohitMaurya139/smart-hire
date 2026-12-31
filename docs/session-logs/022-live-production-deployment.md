# Session Log 022 — Live Production Deployment (Vercel + AWS EC2 + Caddy HTTPS)

- **Date:** 2026-12-27
- **Branch:** `master` (`d6c2f48` pushed to `origin/master`)
- **Live Frontend:** https://smart-hire-drab-tau.vercel.app
- **Live Backend API:** https://smarthire-rohit.duckdns.org
- **Database Head:** `d1e2f3a4b5c6 (head)` (PostgreSQL 16 private Docker network)

---

## Summary of Completed Deployment
1. **Clean Build & Push:** Verified `pnpm.cmd --dir frontend run build` (`24/24` static pages built in `18.2s`, zero errors) after stopping `next dev`; committed and pushed `d6c2f48` to `https://github.com/RohitMaurya139/smart-hire.git`.
2. **AWS Cost Guard:** Created AWS Budgets **`My Zero-Spend Budget` (`$1.00`)** in `ap-south-1` (Mumbai) — status `OK`.
3. **EC2 Provisioning:** Launched `smarthire-api` (`i-025f8a3e3fa5a9d0c`, `t3.micro`, Ubuntu `26.04.1 LTS`, `20 GiB gp3`, Public IPv4 `13.204.85.168`, SSH port `22` locked to user IP, `80`/`443` public). Added `2 GB` swapfile and installed Docker `29.10.2` + Compose `v5.8.1`.
4. **Free HTTPS Domain:** Configured DuckDNS `smarthire-rohit.duckdns.org` → `13.204.85.168`.
5. **Backend Stack Live:** Cloned repo on EC2, generated isolated server-only `~/smarthire/.env` (fresh `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, `SMTP_ENCRYPTION_KEY`), and ran `docker compose -f docker-compose.prod.yml up -d --build`. Backend image built in `45.3s`, Postgres 16 healthy, Alembic auto-migrated, persistent `smarthire_uploads` volume mounted, and Caddy obtained Let's Encrypt TLS automatically.
6. **Vercel Frontend Live:** Imported `RohitMaurya139/smart-hire` with `Root Directory = frontend` and `NEXT_PUBLIC_API_BASE_URL=https://smarthire-rohit.duckdns.org/api/v1`; deployed to `https://smart-hire-drab-tau.vercel.app` in 1 minute.
7. **CORS Wired & Verified:** Updated `CORS_ORIGINS` & `FRONTEND_URL` on EC2 to `https://smart-hire-drab-tau.vercel.app`, recreated `backend`, and confirmed `OPTIONS /api/v1/auth/login` returned `access-control-allow-origin: https://smart-hire-drab-tau.vercel.app`.
8. **Live UI Smoke Check:** Verified `/register` → **Continue with Google** (fixed 1 extra `=` typo in EC2 `GOOGLE_CLIENT_SECRET`, `len=35`) → `/onboarding` → created workspace **`Rohit InfoTech Pvt. Ltd`** (Owner) → `/dashboard` → **`/dashboard/assistant` JD Draft Studio** generated a full Backend Developer JD via live **`groq · openai/gpt-oss-20b`** fallback (proving `LLMRouter` automatic fallback & provenance badge work live in production!).

## Small Follow-Up UI Notes Spotted
- `/dashboard` overview badge displays `AI Engine: GEMINI (₹0 mode)` — consider showing `(₹0 mode)` only for `mock` provider.
- Optional: check EC2 backend logs to confirm why JD Draft fell back from `gemini-helium` to `groq · openai/gpt-oss-20b` (e.g., quota/rate limit vs model routing).

## Verified Production Outputs
- `https://smarthire-rohit.duckdns.org/health` *(after enabling live AI keys in EC2 `~/smarthire/.env`)*:
  `{"status":"ok","app":"SmartHire","environment":"production","ai_provider":"gemini","ai_model":"gemini-helium","ai_available":true,"ai_fallback_providers":["groq"],"ai_registered_providers":["mock","gemini","groq","nvidia"],"database_dialect":"postgresql"}`
- `https://smarthire-rohit.duckdns.org/api/v1/auth/config`:
  `{"google_oauth_enabled":true,"google_setup_doc":"docs/GOOGLE_OAUTH_SETUP.md"}`
- CORS preflight: `access-control-allow-origin: https://smart-hire-drab-tau.vercel.app`

## Security Reminders Noted
- DuckDNS account token appeared in a setup screenshot — user advised to click **`recreate token`** on DuckDNS (keeps domain working).
- All secrets remain strictly inside server-only `~/smarthire/.env` (never in Vercel, GitHub, or screenshots).

## Next Steps
1. Configure Google OAuth callback & origin in Google Cloud Console and add `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` to EC2 `~/smarthire/.env`.
2. Add `GEMINI_API_KEY`, `GROQ_API_KEY`, `AI_PROVIDER`, `AI_FALLBACK_PROVIDERS`, and optional `AI_EMBEDDING_PROVIDER` to EC2 `~/smarthire/.env`, restart `backend`, and verify `/health` + live OAuth + AI + Custom SMTP test email.
3. Commit & push updated docs (`docs/DEPLOYMENT_GUIDE.md`, `PROJECT_PROGRESS.md`, `CURRENT_TASK.md`, `CHANGELOG.md`, `022-live-production-deployment.md`).
