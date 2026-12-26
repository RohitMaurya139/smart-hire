# HireFlow AI

**Hire Smarter. Screen Faster. Build Better Teams.**

Multi-tenant AI-powered Applicant Tracking System (ATS) and recruitment workflow automation SaaS built for SMBs, startups, and recruitment agencies — designed with **explainability, privacy, human control, and a ₹0 development budget**.

> **Permanent source of truth:** [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md)
> **Live progress:** [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md)
> **Decisions log:** [`docs/DECISIONS.md`](./docs/DECISIONS.md)

---

## Architecture (Modular Monolith)

```text
hireflow-ai/
├── frontend/     # Next.js (App Router), React, TypeScript strict, Tailwind CSS
├── backend/      # FastAPI (/api/v1), Pydantic v2, SQLAlchemy 2.x, Alembic, pytest
├── ai_engine/    # Provider-agnostic LLM adapter (mock default; Gemini/Groq/NVIDIA in Phase 2)
├── docs/         # PRD, architecture, schema + ER diagram, API, AI design, security, roadmap
├── scripts/      # Synthetic seed script (zero real PII)
└── docker-compose.yml
```

## Quick Start (Local Development — ₹0)

### Prerequisites
- Python 3.11+ (or [`uv`](https://docs.astral.sh/uv/) — detected locally with Python 3.12.6)
- Node.js 20+ (and `npm.cmd` / `pnpm.cmd` on Windows PowerShell if `.ps1` execution policy is restricted)
- Optional: Docker Desktop for local PostgreSQL 16 (defaults to local SQLite file if `DATABASE_URL` isn't set)

### 1. Environment Configuration
Copy `.env.example` to `.env` (never commit `.env`):
```powershell
Copy-Item .env.example .env
```

*(Optional)* Start PostgreSQL 16 with Docker Compose:
```powershell
docker compose up -d postgres
```

### 2. Backend Setup (`localhost:8000`)
```powershell
cd backend
uv venv --python 3.12
uv pip install -e ".[dev]"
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
Open http://localhost:3000.

### 4. Run Automated Checks
Backend tests (runs on in-memory SQLite + `mock` AI provider, zero API keys needed):
```powershell
backend\.venv\Scripts\pytest.exe backend
```
Frontend typecheck & production build:
```powershell
cd frontend
pnpm.cmd run typecheck
pnpm.cmd run build
```

## Documentation Index

- [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) — Canonical source of truth
- [`GEMINI.md`](./GEMINI.md) — Google Antigravity instructions
- [`AGENTS.md`](./AGENTS.md) — Universal coding-agent instructions
- [`docs/PRD.md`](./docs/PRD.md) — Product requirements & 12 modules
- [`docs/SYSTEM_ARCHITECTURE.md`](./docs/SYSTEM_ARCHITECTURE.md) — Modular monolith architecture
- [`docs/DATABASE_SCHEMA.md`](./docs/DATABASE_SCHEMA.md) — Normalized schema & Mermaid ER diagram
- [`docs/API_DOCUMENTATION.md`](./docs/API_DOCUMENTATION.md) — `/api/v1` REST contracts
- [`docs/AI_AGENT_DESIGN.md`](./docs/AI_AGENT_DESIGN.md) — Provider abstraction & 8 AI workflows
- [`docs/SECURITY_PRIVACY.md`](./docs/SECURITY_PRIVACY.md) — Security, privacy & responsible AI
- [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md) — Phased execution roadmap
- [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md) — Current implementation status
- [`docs/DECISIONS.md`](./docs/DECISIONS.md) — Architectural decision log (ADRs)
