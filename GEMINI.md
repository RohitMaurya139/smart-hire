# GEMINI.md — Google Antigravity Instructions for SmartHire

> **Official Brand:** **SmartHire** — *Hire Smarter. Grow Faster.* (repo directory retained as `hireflow-ai/`)
> **Workspace:** Multi-tenant AI-powered ATS & recruitment workflow automation SaaS.
> **Canonical source of truth:** [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md)
> **Universal agent rules:** [`AGENTS.md`](./AGENTS.md)

## Mandatory Session Startup Checklist

Before planning, editing, or writing any code in a new conversation or task:

1. **Read [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) completely.** Do not skip sections or rely on assumptions from previous chats.
2. **Read [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md)** for the verified summary of completed, partial, and remaining work.
3. **Read [`docs/CURRENT_TASK.md`](./docs/CURRENT_TASK.md)** for the exact active task, blockers, and next action.
4. **Read [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md)** and **[`docs/DECISIONS.md`](./docs/DECISIONS.md)** to respect milestones, dependencies, and prior decisions.
5. **Read [`AGENTS.md`](./AGENTS.md)** for shared engineering, security, testing, and code-organization rules.
6. **Inspect the actual repository and Git status** (`git status`, directory structure, relevant source files). Use the actual code as ground truth when docs and code disagree. Never assume a planned feature exists or regenerate the project from scratch.

## Working Principles in Antigravity

- **Preserve existing work.** Inspect files before modifying them; never delete or overwrite existing documentation or working code blindly.
- **Follow the documented modular monolith architecture.** Keep `frontend/` (Next.js App Router + TypeScript strict), `backend/` (FastAPI + SQLAlchemy 2.x + Pydantic v2 + PostgreSQL), and `ai_engine/` (provider-agnostic LLM layer + LangChain/LangGraph workflows) cleanly separated.
- **Never duplicate existing functionality.** Check existing services, repositories, schemas, routes, hooks, and UI components before adding new ones.
- **Keep business logic out of FastAPI route handlers.** Put rules in services, queries in repositories, validation in Pydantic schemas, and auth/tenant checks in shared dependencies.
- **Respect the ₹0 budget constraint.** Do not introduce paid APIs, paid SaaS services, billing setups, Ollama, or large local LLMs. Always keep `mock` AI provider working so tests and local runs need zero API keys.
- **Enforce responsible AI and tenant isolation.** Never expose API keys to the frontend, never trust client-supplied `organization_id` without server-side membership verification, never let AI autonomously hire/reject candidates, and never score using protected traits.
- **Work incrementally and verify honestly.** Implement one coherent milestone at a time, run real tests/checks, report failures honestly, and leave the repository runnable.

## Mandatory Documentation Updates After Meaningful Work

After completing any meaningful implementation task or milestone, update:

1. [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md) — completed items, files changed, tests actually run & results, known bugs, next milestone.
2. [`docs/CURRENT_TASK.md`](./docs/CURRENT_TASK.md) — exact active task status, files changed, blockers, and next action.
3. [`docs/CHANGELOG.md`](./docs/CHANGELOG.md) — chronological summary of meaningful implementation changes.
4. [`docs/DECISIONS.md`](./docs/DECISIONS.md) — any new architectural, dependency, schema, or security decision with rationale and alternatives considered (never erase prior ADRs).
5. [`docs/session-logs/`](./docs/session-logs/) — add a **new sequential numbered session report** without overwriting older reports.
6. [`PROJECT_CONTEXT.md`](./PROJECT_CONTEXT.md) — only when product requirements, brand, stack choices, architecture, or core policies change (do not replace it with a summary).
7. Relevant spec docs (`docs/DATABASE_SCHEMA.md`, `docs/API_DOCUMENTATION.md`, `docs/AI_AGENT_DESIGN.md`, `docs/SECURITY_PRIVACY.md`) and [`README.md`](./README.md) when contracts or setup commands change.

## Key Local References

- Product Requirements: [`docs/PRD.md`](./docs/PRD.md)
- System Architecture: [`docs/SYSTEM_ARCHITECTURE.md`](./docs/SYSTEM_ARCHITECTURE.md)
- Database Schema & ER Diagram: [`docs/DATABASE_SCHEMA.md`](./docs/DATABASE_SCHEMA.md)
- API Specification: [`docs/API_DOCUMENTATION.md`](./docs/API_DOCUMENTATION.md)
- AI Agent & Provider Design: [`docs/AI_AGENT_DESIGN.md`](./docs/AI_AGENT_DESIGN.md)
- Security & Privacy: [`docs/SECURITY_PRIVACY.md`](./docs/SECURITY_PRIVACY.md)
- Design System: [`docs/DESIGN_SYSTEM.md`](./docs/DESIGN_SYSTEM.md)
- UI/UX Specialist Agent: [`docs/agents/UI_UX_AGENT.md`](./docs/agents/UI_UX_AGENT.md)
- Google OAuth Setup: [`docs/GOOGLE_OAUTH_SETUP.md`](./docs/GOOGLE_OAUTH_SETUP.md)
- Roadmap: [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md)

## UI/UX & Public-First Guardrails

- Keep `/` as the premium public landing page; logout always returns users to `/`.
- Consult `docs/DESIGN_SYSTEM.md` and `docs/agents/UI_UX_AGENT.md` before changing frontend UI.
- Never fabricate customer logos, testimonials, counts, awards, or fake OAuth login.
