# SmartHire

**Hire Smarter. Grow Faster.**

Multi-tenant AI-powered Applicant Tracking System (ATS) and recruitment workflow automation SaaS built for SMBs, startups, and recruitment agencies — designed with **explainability, privacy, human control, and a ₹0 development budget**. *(Repository directory retained as `hireflow-ai/`.)*

> **Permanent source of truth:** [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md)
> **Live progress:** [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md)
> **Decisions log:** [`docs/DECISIONS.md`](./docs/DECISIONS.md)
> **Deployment guide:** [`docs/DEPLOYMENT_GUIDE.md`](./docs/DEPLOYMENT_GUIDE.md)

---

## Architecture (Modular Monolith)

```text
hireflow-ai/
├── frontend/     # Next.js 15.5 (App Router), React 19, TypeScript strict, Tailwind CSS, Recharts
├── backend/      # FastAPI (/api/v1), Pydantic v2, SQLAlchemy 2.x, Alembic, pytest (42 tests)
├── ai_engine/    # Centralized multi-LLM router (mock default; Gemini, Groq, NVIDIA) & embeddings
├── docs/         # PRD, architecture, schema + ER diagram, API, AI design, security, deployment
├── scripts/      # Synthetic seed script (zero real PII)
└── docker-compose.yml
```

## Quick Start (Local Development — ₹0)

### 1. Environment Configuration
Copy `.env.example` to `.env` (never commit `.env`):
```powershell
Copy-Item .env.example .env
```

*(Optional)* Start PostgreSQL 16 with Docker Compose:
```powershell
docker compose up -d postgres
```
Or run the full containerized stack (`postgres` + `backend` + `frontend`):
```powershell
docker compose --profile full up --build
```

### 2. Backend Setup (`localhost:8000`)
```powershell
cd backend
uv venv --python 3.12
uv pip install -e ".[dev]"
.\.venv\Scripts\alembic.exe upgrade head
cd ..
```

Seed strictly synthetic sample workspace (optional):
```powershell
backend\.venv\Scripts\python.exe scripts\seed_dev.py
```
- Demo workspace: `Kaveri Tech Solutions`
- Demo email: `ananya.demo@hireflow.example.com`
- Demo password: `DemoPassword123`

Run the FastAPI server:
```powershell
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```
- Health check: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs

### 3. Frontend Setup (`localhost:3000`)
```powershell
cd frontend
pnpm.cmd install
pnpm.cmd dev
```
Open http://localhost:3000 (public landing page first; `/dashboard` requires auth).

### 4. Run Automated Checks
```powershell
backend\.venv\Scripts\ruff.exe check --config backend\pyproject.toml ai_engine backend scripts
backend\.venv\Scripts\pytest.exe backend -v
pnpm.cmd --dir frontend run typecheck
pnpm.cmd --dir frontend run build
```

## Documentation Index

- [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) — Canonical source of truth
- [`GEMINI.md`](./GEMINI.md) / [`AGENTS.md`](./AGENTS.md) — Coding-agent instructions
- [`docs/PRD.md`](./docs/PRD.md) — Product requirements & 12 modules
- [`docs/SYSTEM_ARCHITECTURE.md`](./docs/SYSTEM_ARCHITECTURE.md) — Modular monolith architecture
- [`docs/DATABASE_SCHEMA.md`](./docs/DATABASE_SCHEMA.md) — Normalized schema & Mermaid ER diagram
- [`docs/API_DOCUMENTATION.md`](./docs/API_DOCUMENTATION.md) — `/api/v1` REST contracts
- [`docs/AI_AGENT_DESIGN.md`](./docs/AI_AGENT_DESIGN.md) — Provider abstraction & workflows
- [`docs/SECURITY_PRIVACY.md`](./docs/SECURITY_PRIVACY.md) — Security, privacy & responsible AI
- [`docs/DESIGN_SYSTEM.md`](./docs/DESIGN_SYSTEM.md) — Official SmartHire design system
- [`docs/GOOGLE_OAUTH_SETUP.md`](./docs/GOOGLE_OAUTH_SETUP.md) — Google Cloud Console OAuth guide
- [`docs/SMTP_SETUP_GUIDE.md`](./docs/SMTP_SETUP_GUIDE.md) — Free SMTP / Gmail App Password setup guide
- [`docs/DEPLOYMENT_GUIDE.md`](./docs/DEPLOYMENT_GUIDE.md) — Docker & ₹0 free-tier hosting evaluation
- [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md) — Phased execution roadmap (Phases 0–6 complete)
- [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md) — Verified status & test results
- [`docs/DECISIONS.md`](./docs/DECISIONS.md) — Architectural decision log (`ADR-001`–`ADR-017`)
