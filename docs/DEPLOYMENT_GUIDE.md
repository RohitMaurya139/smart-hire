# Deployment Guide — SmartHire (₹0 Free-Tier Evaluation & Production Runbook)

> **Budget Rule:** ₹0 development and initial hosting target. Always re-check current vendor pricing/terms before enabling any account feature, and **never attach paid billing automatically**.

---

## 0. Live Production Environment (Deployed 2026-12-27)

| Layer | Live Endpoint / Location | Notes |
|---|---|---|
| **Frontend (Vercel Hobby)** | https://smart-hire-drab-tau.vercel.app | Next.js 15.5.31 (`Root Directory = frontend`, `NEXT_PUBLIC_API_BASE_URL=https://smarthire-rohit.duckdns.org/api/v1`) |
| **Backend API (AWS EC2 `ap-south-1b`)** | https://smarthire-rohit.duckdns.org | `t3.micro` Ubuntu 26.04.1 LTS, `20 GiB gp3`, `2 GB` swap, Docker Compose + Caddy Let's Encrypt HTTPS |
| **Health Check** | https://smarthire-rohit.duckdns.org/health | Verified `status: ok`, `environment: production`, `database_dialect: postgresql` |
| **Database (PostgreSQL 16)** | Private Docker network (`smarthire_pgdata`) | Not exposed publicly; Alembic migrated automatically on startup (`d1e2f3a4b5c6`) |
| **Uploaded Resumes** | Persistent Docker volume (`smarthire_uploads`) | Mounted at `/app/backend/storage` |
| **Google OAuth Callback** | `https://smarthire-rohit.duckdns.org/api/v1/auth/google/callback` | Configure in Google Cloud Console alongside origin `https://smart-hire-drab-tau.vercel.app` |
| **DNS (Free)** | DuckDNS (`smarthire-rohit.duckdns.org`) | Points to EC2 Public IPv4 (`13.204.85.168`); update in DuckDNS if instance is stopped/restarted |
| **Cost Guard** | AWS Budgets (`My Zero-Spend Budget`, `$1.00`) | Active in `ap-south-1` |

---

## 1. Local Docker Deployment

PostgreSQL 16 only (recommended for local dev; use `POSTGRES_PORT=5439` on Windows if `5432` is busy):
```powershell
docker compose up -d postgres
```

Full containerized local stack (`postgres` + `backend` + `frontend`):
```powershell
docker compose --profile full up --build
```
*(Backend runs `alembic upgrade head` automatically on boot via `backend/Dockerfile`.)*

---

## 2. Free-Tier Cloud Hosting Evaluation (Zero-Budget Options)

| Layer | Candidate Free Tier | Key Caveats to Verify |
|---|---|---|
| **Frontend (Next.js)** | **Vercel Hobby** (free) or **Cloudflare Pages** (free) | Check current Hobby non-commercial/personal terms before launching a paid commercial SaaS. Set Root Directory to `frontend` and `NEXT_PUBLIC_API_BASE_URL` to your deployed backend `/api/v1`. |
| **Backend (FastAPI)** | **AWS EC2 Free Tier** *(selected — full SMTP + persistent disk)* or **Render Free Web Service** *(demo only — blocks SMTP!)* | **Verified caveat:** Render Free blocks outbound SMTP ports **`465` and `587`** (connections hang/time out), breaking Gmail App Password & per-workspace Custom SMTP. AWS EC2 leaves `587`/`465` open and keeps EBS storage persistent (requires card verification + strict AWS Budgets alert). |
| **Database (PostgreSQL 16)** | **Self-hosted PostgreSQL 16 container on EC2** *(zero extra vendor)*, or **Neon Free** / **Supabase Free Postgres** | Running `postgres:16-alpine` inside `docker-compose.prod.yml` keeps data on the private Docker network with zero cold-start pauses. On `1 GB` RAM EC2 instances, add a `2 GB` swapfile before building images. |
| **AI Providers** | **Mock (default)**, **Groq Free Tier**, **Gemini Free Tier**, **NVIDIA NIM** | Keep `AI_PROVIDER=mock` until data-privacy policies are reviewed. Do not put real candidate PII through free endpoints that allow model training. Note `gemini-helium` is paid-standard beyond lightweight checks. |

---

## 3. Selected Production Runbook: Vercel + AWS EC2 Free Tier (Docker Compose + Caddy HTTPS)

Files in this repo powering this deployment:
- `docker-compose.prod.yml` — private `postgres:16-alpine` + `backend` (persistent `smarthire_uploads` volume) + `caddy` (automatic Let's Encrypt HTTPS). Only ports `80`/`443` are published.
- `Caddyfile` — TLS termination and reverse proxy to `backend:8000` (`max_size 100MB` for bulk resume uploads).
- `.dockerignore` — blocks `.env`, `.git`, `frontend/`, `.venv`, local DBs, and `storage/` from the backend Docker build context.
- `frontend/vercel.json` — Next.js framework preset + baseline frontend security headers.

### Step 3.1 — AWS Account Safety & EC2 Launch
1. Create an **AWS Budgets** alert first (e.g., **\$1.00** monthly threshold + email notification).
2. Launch an **Ubuntu 24.04 LTS** Free Tier eligible instance (`t2.micro` or `t3.micro`, verify eligibility in your region), `20–30 GB` gp3 EBS volume.
3. Allocate and associate an **Elastic IP** so your DNS A record stays stable across reboots.
4. Configure **Security Group Inbound Rules** ONLY:
   - `SSH (22)` → **My IP** only
   - `HTTP (80)` → `0.0.0.0/0` (Let's Encrypt ACME challenge + HTTPS redirect)
   - `HTTPS (443)` TCP & UDP → `0.0.0.0/0`
   - Do **NOT** open `5432` or `8000` publicly.
   - Leave default **Outbound** rule (`All traffic`) so SMTP ports `587` and `465` work for Gmail & per-workspace Custom SMTP.
5. Point a DNS **A record** (e.g., `api.<your-domain>`) to the Elastic IP. *(Tip: `sslip.io` or DuckDNS work for free zero-domain testing if you don't own a custom domain yet.)*

### Step 3.2 — Prepare Server (Docker + 2 GB Swap for 1 GB RAM Free Tier)
```bash
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y ca-certificates curl git

# 2 GB swap prevents OOM during Docker image builds on 1 GB RAM micro instances
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Install official Docker Engine + Compose plugin
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker "$USER"
# Log out and back in so docker group takes effect
```

### Step 3.3 — Clone Repo & Create Server-Only `.env`
```bash
git clone <your-repo-url> smarthire
cd smarthire
cp .env.example .env
chmod 600 .env
```

Generate strong secrets (do **not** commit or paste into frontend):
```bash
# JWT secret (min 32 chars)
openssl rand -hex 32

# Postgres password (alphanumeric avoids URL-encoding issues inside DATABASE_URL)
openssl rand -hex 24

# Fernet key for encrypting per-workspace custom SMTP passwords
python3 -c "import secrets, base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"
```

Set these required values in `.env` on EC2:
- `APP_ENV=production` *(enables HSTS, strict JWT guard, disables `create_all`)*
- `API_DOMAIN=api.<your-domain>` *(used by Caddy for automatic HTTPS)*
- `POSTGRES_USER=smarthire`
- `POSTGRES_PASSWORD=<generated-hex-24>`
- `POSTGRES_DB=smarthire`
- `JWT_SECRET_KEY=<generated-hex-32>`
- `SMTP_ENCRYPTION_KEY=<generated-fernet-key>`
- `CORS_ORIGINS=https://<your-vercel-domain>` *(comma-separated if adding custom frontend domain)*
- `FRONTEND_URL=https://<your-vercel-domain>`
- `RATE_LIMIT_ENABLED=true`
- `AI_PROVIDER=mock` *(or explicitly verified free-tier provider)*
- `EMAIL_BACKEND=sandbox` *(switch to `smtp` once platform fallback Gmail App Password is configured; per-workspace Custom SMTP works directly inside `/dashboard/settings` regardless of platform fallback)*
- *(Optional Google OAuth)* `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI=https://api.<your-domain>/api/v1/auth/google/callback`

### Step 3.4 — Boot Stack & Verify HTTPS
```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f backend
curl -sS https://api.<your-domain>/health
```
*(Backend automatically runs `alembic upgrade head` on startup.)*

### Step 3.5 — Deploy Frontend on Vercel
1. Import the GitHub repository into **Vercel**.
2. Set **Root Directory** to `frontend`.
3. Add environment variable:
   - `NEXT_PUBLIC_API_BASE_URL=https://api.<your-domain>/api/v1`
   - *(NEVER add `JWT_SECRET_KEY`, `SMTP_*`, `GOOGLE_CLIENT_SECRET`, or AI API keys to Vercel!)*
4. Deploy and copy the resulting `https://<project>.vercel.app` URL.
5. Update `CORS_ORIGINS` and `FRONTEND_URL` in EC2 `.env` to match, then run:
   ```bash
   docker compose -f docker-compose.prod.yml up -d backend
   ```
6. If using Google OAuth, add the exact callback URI (`https://api.<your-domain>/api/v1/auth/google/callback`) and frontend origin (`https://<project>.vercel.app`) in Google Cloud Console (`docs/GOOGLE_OAUTH_SETUP.md`).

### Step 3.6 — Backup & Maintenance Commands
```bash
# Database dump (run periodically or via cron)
docker exec smarthire-postgres-prod pg_dump -U smarthire smarthire | gzip > "backup-$(date +%F).sql.gz"

# Update after git push
git pull && docker compose -f docker-compose.prod.yml up -d --build backend
```

---

## 4. Production Verification Checklist

- [ ] `https://api.<your-domain>/health` returns `"status": "ok"`, `"environment": "production"`, `"database_dialect": "postgresql"`.
- [ ] `https://<your-vercel-domain>` renders the public landing page (`/`) with zero console/CORS errors.
- [ ] Register/login (and Google OAuth if configured) redirects cleanly to `/dashboard`.
- [ ] Upload a synthetic PDF/DOCX resume, restart backend container (`docker compose -f docker-compose.prod.yml restart backend`), confirm file persists in `smarthire_uploads`.
- [ ] In `/dashboard/settings` (as Owner/Admin), configure Custom SMTP and run **Send Test Email** to confirm ports `587`/`465` work end-to-end.

---

## 5. Security Hardening Notes

- **Implemented in Phases 6–7 & Deployment Prep:**
  - Security headers middleware (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`, `HSTS` in production).
  - Sliding-window rate limiting on `/auth/login`, `/auth/register`, `/auth/google/start`, and `/public/jobs/{id}/apply` (`429` + `Retry-After`).
  - Strict CORS allowlist (no wildcard methods/headers).
  - Production startup refusal for weak/default `JWT_SECRET_KEY`.
  - Non-root Docker runtime users (`smarthire`, `nextjs`) + root `.dockerignore` excluding `.env`/secrets.
  - Private Docker network isolating Postgres (`5432`) and FastAPI (`8000`) behind Caddy HTTPS.
  - Owner/Admin-only read redaction & write protection for Custom SMTP (`ADR-020`).
  - Initial Alembic migration (`5c16300dae80`) through `d1e2f3a4b5c6 (head)` verified.
- **Follow-up before real commercial launch:**
  - Migrate JWT storage from browser `localStorage` to `HttpOnly; Secure; SameSite=Lax` cookies with CSRF double-submit token.
  - Replace local/EBS volume `StorageBackend` with encrypted private object storage (e.g., Cloudflare R2 free tier) + signed download URLs.
  - Add Playwright E2E browser smoke suite in CI.
  - Enable automated off-box DB backups (cron + encrypted storage).
