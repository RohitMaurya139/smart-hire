# SmartHire — Permanent Project Context *(formerly working title: HireFlow AI)*

> **Official Brand:** **SmartHire** — *Hire Smarter. Grow Faster.* (see **Section 19** for rebrand record; do not append "AI" to the brand name).
> **Document role:** Single source of truth for product requirements, brand identity, architecture, technology choices, engineering rules, security constraints, multi-LLM strategy, and zero-budget rules.
> **Memory index:** [`GEMINI.md`](./GEMINI.md) · [`AGENTS.md`](./AGENTS.md) · [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md) · [`docs/CURRENT_TASK.md`](./docs/CURRENT_TASK.md) · [`docs/DEVELOPMENT_ROADMAP.md`](./docs/DEVELOPMENT_ROADMAP.md) · [`docs/DECISIONS.md`](./docs/DECISIONS.md) · [`docs/CHANGELOG.md`](./docs/CHANGELOG.md) · [`docs/session-logs/`](./docs/session-logs/)
> **Project status:** Phases 0–7, encrypted per-workspace Custom SMTP (`ADR-019`/`ADR-020`), and live production deployment (Vercel frontend + AWS EC2 Free Tier backend + PostgreSQL 16 + Caddy HTTPS, `ADR-021`) complete. See [`docs/PROJECT_PROGRESS.md`](./docs/PROJECT_PROGRESS.md) and [`docs/CURRENT_TASK.md`](./docs/CURRENT_TASK.md) for current verification and backlog status.
> **Budget constraint:** Target ₹0 for development and initial deployment. Never assume paid services are acceptable.
> **Primary market:** India initially, with an architecture that can later support global customers.
> **Initial customers:** Small and medium-sized businesses (SMBs) and recruitment agencies.
> **Product category:** Multi-tenant AI-powered Applicant Tracking System (ATS) and recruitment workflow automation SaaS.

---

## 1. Product identity

**Name:** HireFlow AI  
**Tagline:** Hire Smarter. Screen Faster. Build Better Teams.

HireFlow AI is a web-based recruitment workspace that helps organizations manage job openings, applications, resumes, candidate profiles, job-related evidence matching, interview preparation, recruitment pipelines, communications, and hiring analytics.

The product should do more than provide a chatbot or a resume-scoring wrapper. It should support complete, useful recruitment workflows and explain what the AI did, what evidence it used, and what still requires human review.

### Product vision

Help SMBs and recruitment agencies reduce repetitive recruitment administration while keeping hiring decisions transparent, explainable, fair, privacy-conscious, and under human control.

### Core value proposition

- Centralize job and candidate management.
- Parse resumes into structured, verifiable candidate profiles.
- Compare job requirements with resume evidence.
- Help recruiters prepare consistent, job-related interviews.
- Track candidate progress through a recruitment pipeline.
- Draft communications and recruitment reports.
- Provide useful analytics from the organization's own recruitment data.

### Explicit product boundaries

- HireFlow AI is decision-support software, not an autonomous hiring decision-maker.
- AI must not automatically hire, reject, or make final shortlist decisions.
- Do not infer personality, honesty, culture fit, competence, or protected traits from a resume, name, photograph, voice, or other proxy.
- Do not use age, gender, religion, caste, ethnicity, disability, marital status, photographs, or other protected/sensitive characteristics to score or rank candidates.
- Do not claim that an AI match score predicts job performance.
- A missing resume detail means “not found / unknown”, not proof that the candidate lacks that skill.
- Every AI-generated assessment must be reviewable and explainable with supporting evidence and uncertainty.

---

## 2. Target users and roles

### Initial customer segments

1. Small and medium-sized businesses in India.
2. Recruitment and staffing agencies in India.

Do not overbuild for large enterprise HRMS needs in the MVP. Keep the architecture extensible.

### Application roles

**Organization Owner / Admin**
- Creates and configures an organization workspace.
- Invites and manages team members.
- Assigns roles and permissions.
- Manages organization settings and data retention.
- Views organization-level recruitment information.

**Recruiter / HR Manager**
- Creates and manages job openings.
- Uploads and reviews resumes.
- Reviews AI extraction and matching evidence.
- Manages candidate applications and pipeline stages.
- Schedules interviews and prepares communication.
- Views recruitment analytics.

**Interviewer**
- Views only candidates and interviews assigned to them.
- Reviews permitted candidate information.
- Uses interview rubrics and submits feedback.
- Cannot access unrelated organization data or administer the workspace.

**Candidate / Applicant**
- Views public job openings.
- Submits an application and resume.
- Provides required consent and application information.
- Views their own application status where enabled.
- Can request correction/deletion through the defined process.

**Platform Super Admin**
- Platform-level operational role only.
- Must not have routine unrestricted access to resume contents.
- Any exceptional support access must be authorized, audited, and minimized.

Enforce authorization on the backend for every protected operation. Hiding a frontend control is not authorization.

---

## 3. Product modules and functional requirements

### Module 1 — Authentication and organization workspaces
- Registration, login, logout, session handling, password reset.
- Organization creation and membership.
- Invite members (email delivery may initially be simulated or manually handled).
- Role-based access control.
- Organization-scoped data isolation.
- Account and organization settings.

### Module 2 — Job management
- Create, view, edit, publish, pause, close, and archive jobs.
- Fields: title, department, location, work mode, employment type, experience range, required skills, preferred skills, responsibilities, qualifications, salary range (optional), application instructions, status, and closing date.
- AI-assisted job description drafting and improvement.
- AI suggestions must be editable and explicitly approved before publication.
- Store job requirements in structured form, not only as free text.
- Keep a record of job description revisions where practical.

### Module 3 — Candidate applications and resume ingestion
- Public job listing and application form.
- Recruiter upload of individual and multiple resumes.
- Initial file support: PDF and DOCX.
- Validate MIME type, extension, size, and file content.
- Reject unsupported, encrypted, malformed, or oversized files safely.
- Use generated storage keys, not user-supplied paths.
- Extract text with appropriate Python libraries.
- Store original file only when needed and with access controls.
- Track processing status: uploaded, queued, processing, completed, failed, needs_review.
- Detect likely duplicate applications carefully; never merge records automatically without a review path.

### Module 4 — Resume parsing and candidate profiles
Extract only job-relevant and application-relevant fields:
- Candidate name and contact details when present.
- Location when voluntarily provided and relevant.
- Education.
- Employment history.
- Skills and technologies.
- Projects.
- Certifications.
- Resume text or relevant excerpts with source references.
- Total experience only when it can be calculated reliably; otherwise mark unknown.

Requirements:
- Use a strict Pydantic schema for model output.
- Validate and normalize all extracted values.
- Preserve provenance: which page/section/text supports a field when feasible.
- Never invent missing details.
- Let recruiters correct parsed fields.
- Track original AI extraction separately from human edits.

### Module 5 — Explainable job-relevance matching
- Compare a candidate profile with one specific job's structured requirements.
- Separate required and preferred criteria.
- Show requirement-by-requirement evidence, source excerpts, and confidence/uncertainty.
- Show “evidence found”, “not found in resume”, and “needs human verification”.
- Allow recruiters to configure job-related criteria and weights transparently.
- Provide a transparent match summary, not a claim of candidate quality or hiring probability.
- Do not use protected traits or proxies.
- Do not automatically reject, hide, or shortlist a candidate based on a score.
- Keep the recruiter in control of all pipeline decisions.
- Log the model/version, prompt version, criteria, and result for auditability.

A numeric score may be used only as a configurable, explainable summary of documented job-related evidence. Prefer a requirement coverage breakdown over a single opaque score.

### Module 6 — Candidate management and ATS pipeline
Initial stages:
- Applied
- Screening
- Shortlisted (human decision)
- Interview
- Selected (human decision)
- Rejected (human decision)
- Withdrawn

Features:
- Candidate list, filters, search, and sorting.
- Candidate detail page and application history.
- Recruiter notes and activity timeline.
- Kanban-style pipeline.
- Manual stage changes with confirmation and audit history.
- Candidate-to-job application relationship.
- Export only with appropriate permission and privacy safeguards.

### Module 7 — AI interview assistant
- Generate role-specific questions from the approved job description and relevant candidate evidence.
- Support technical, behavioral, and HR question categories.
- Support configurable difficulty and interview round.
- Generate evaluation rubrics and expected answer concepts.
- Generate follow-up question suggestions.
- Interviewers submit their own feedback and ratings against job-related rubrics.
- AI may summarize interviewer-provided notes but must not fabricate observations.
- Clearly distinguish AI suggestions from human feedback.
- Voice/video interviewing is not part of the MVP.

### Module 8 — Interview scheduling
- Create interview records with date, time, timezone, duration, round, interviewer, and candidate.
- Track scheduled, completed, cancelled, and rescheduled states.
- Avoid time-zone ambiguity.
- Initially provide internal scheduling and copyable invitation text.
- External calendar integrations are optional future work and must not be assumed free.

### Module 9 — Candidate communication
- Draft application confirmations, interview invitations, reminders, follow-ups, and status updates.
- AI drafts must be editable and approved by a human before sending.
- MVP may use copy-to-clipboard/manual sending or a safe development email sandbox.
- Do not promise real email delivery until a provider is configured and tested.
- Log communication type, recipient, author, and status without unnecessarily duplicating sensitive content.

### Module 10 — Recruitment analytics
Use organization-scoped, correctly defined metrics:
- Active jobs.
- Applications received.
- Candidates by pipeline stage.
- Interviews scheduled/completed.
- Offers / selections recorded by human users.
- Stage conversion rates.
- Time in stage and time-to-hire where dates are reliable.
- Applications by job and date.
- Recruitment funnel visualizations.

AI analytics assistant may answer questions from authorized, aggregated organization data. Validate generated queries and never allow arbitrary model-generated SQL to execute directly.

### Module 11 — AI HR / recruiter assistant
- Conversational interface for authorized recruitment tasks.
- Examples: “Show candidates awaiting interviews”, “Summarize applications for this job”, “Draft interview questions”, “Prepare a weekly recruitment report”.
- Use explicit backend tools with schemas and authorization checks.
- Read-only tools first.
- Any write action (stage changes, invitations, updates, deletion) requires explicit human confirmation.
- Enforce tenant isolation in every tool.
- Log tool calls and outcomes.
- Do not let the model bypass normal service-layer validation.

### Module 12 — Onboarding (later release)
- Convert a human-selected candidate to an onboarding record.
- Joining date and checklist.
- Document checklist and status.
- Onboarding tasks and progress.
- Offer letter draft generation.
- Sensitive identity documents must not be collected in the MVP unless strictly necessary and a secure handling policy exists.

---

## 4. Delivery strategy

Build incrementally. Do not attempt all modules in one large code-generation pass.

### Release 0 — Repository and engineering foundation
- Inspect existing repository before modifying it.
- Create project documentation and instruction files.
- Decide monorepo structure.
- Configure environment variables and `.env.example`.
- Add formatting, linting, type checks, and tests.
- Configure local development.
- Add Docker Compose for local services only if it makes setup simpler.
- Create a clear README with exact setup commands.

### Release 1 — MVP
1. Authentication and organization workspace.
2. Role-based access control and tenant isolation.
3. Recruiter dashboard.
4. Job CRUD and public job detail.
5. Candidate application form.
6. PDF/DOCX resume upload and safe parsing.
7. Structured candidate profile.
8. AI resume extraction with schema validation.
9. Explainable job-relevance matching.
10. Candidate list, detail, and pipeline.
11. AI interview question generation.
12. Basic recruitment analytics.
13. Tests, security checks, and usable documentation.

### Release 2 — Workflow automation and agents
- Background/bulk resume processing.
- LangGraph supervisor and specialized agents.
- Interview scheduling.
- Email draft workflows.
- Recruiter assistant with safe tools.
- Advanced analytics and reports.
- Langfuse tracing if feasible within the no-cost target.

### Release 3 — SaaS expansion
- Candidate portal improvements.
- Onboarding.
- Subscription and usage metering only when a business model is selected.
- Organization-level audit and administration improvements.
- Optional external integrations.
- Production deployment and operational hardening.

Keep a working application at the end of every milestone. Do not leave the repository in a broken state.

---

## 5. Technology stack

Use this as the preferred stack. Before adding a dependency, verify that it is necessary, maintained, compatible, and does not introduce an unavoidable paid service.

### Frontend
- Next.js (App Router)
- React
- TypeScript (strict mode)
- Tailwind CSS
- shadcn/ui
- React Hook Form
- Zod for client-side form validation
- TanStack Query when server-state complexity warrants it
- Recharts for analytics if needed

### Backend
- Python
- FastAPI
- Pydantic
- SQLAlchemy 2.x
- Alembic migrations
- PostgreSQL
- JWT/session-based authentication with secure password handling, or a carefully configured free authentication service.
- Service-layer architecture; keep business rules out of route handlers.

### AI layer
- LangChain for model integrations, prompt composition, and structured model interaction where useful.
- LangGraph for stateful multi-step workflows and agent orchestration.
- Use the user's available free LLM API access from NVIDIA, Google Gemini, Groq, and other providers where suitable.
- Do not hardcode one provider as the only or permanent default. Select providers and models according to task quality, context limits, structured-output support, latency, availability, rate limits, and current free-tier terms.
- Implement a provider-agnostic LLM integration layer with a common interface for chat/completion, structured output, model metadata, and health/status reporting.
- Make provider and model selection configurable through environment variables and application configuration; keep API keys exclusively on the backend.
- Support per-task model routing where useful (for example, resume extraction, matching explanations, interview question generation, and recruiter assistant). Start with a simple configurable default and add routing only when justified.
- Implement graceful handling for quota exhaustion, rate limits, provider outages, timeouts, malformed responses, and unsupported features. Use bounded retries with backoff where appropriate.
- Allow explicitly configured fallback providers/models, but do not silently change model behavior in a way that hides errors; log the provider/model used for each AI run.
- Provide a mock AI provider so development, tests, and demos can run without any API key or network access.
- Pydantic structured outputs and validation.
- pgvector only when semantic retrieval is actually needed.
- Do not use a large local LLM or require Ollama; the development laptop has limited memory and hosted free-tier APIs are preferred.
- Do not assume an API is free forever. Check current terms, quotas, rate limits, data-use policies, and availability before integration.

### Data and infrastructure
- PostgreSQL as the primary relational database.
- pgvector extension when required.
- Local filesystem storage for local development, behind a storage abstraction.
- Optional free object storage only after verifying current plan and constraints.
- Redis/background queue only when asynchronous workloads justify it. Keep the initial MVP simple.
- Docker and Docker Compose for reproducible local development.
- Git and GitHub for version control.
- Langfuse self-hosted or another no-cost observability approach only if operationally reasonable.

### Deployment target
- Local development first.
- Later evaluate Vercel frontend hosting, a free backend host, and a free database tier.
- Verify current free-plan limits before deployment.
- Do not purchase a domain, VPS, hosting plan, or paid API.
- Do not enable paid billing or enter payment details without explicit user approval.
- The target is ₹0; if a requirement cannot be met reliably for free, explain the limitation and propose a local/deferred alternative instead of silently introducing cost.

---

## 6. High-level architecture

Use a modular monolith initially. Avoid premature microservices.

```text
Browser
  |
  v
Next.js Frontend (TypeScript)
  |
  | HTTPS / JSON
  v
FastAPI Backend
  |
  +-- Authentication & Authorization
  +-- Organization / Tenant Service
  +-- Job Service
  +-- Candidate & Application Service
  +-- Resume Processing Service
  +-- Matching Service
  +-- Interview Service
  +-- Communication Service
  +-- Analytics Service
  +-- Audit Service
  |
  +--------------------+
  |                    |
  v                    v
PostgreSQL          AI Orchestration Layer
  |                    |
  +-- pgvector          +-- LangChain
                       +-- LangGraph workflows
                       +-- Model provider adapter
                       +-- Structured output validation
                       +-- Tool permission checks
```

### Architectural rules
- The frontend must never call LLM providers directly with secret keys.
- All AI requests go through the backend.
- All database access goes through backend services/repositories.
- Enforce organization/tenant scope in every query and tool.
- Use migrations; do not rely on ad hoc production schema changes.
- Use typed request/response models.
- Add pagination and filtering to list endpoints.
- Add idempotency or duplicate protection for expensive/repeated processing jobs.
- Store AI run metadata and status.
- Avoid storing unnecessary prompt data or personal data in logs.
- Add timeouts, retry policies, and graceful provider failure handling.

---

## 7. AI agent design

Do not create agents merely to make the architecture look advanced. Use deterministic service functions for simple CRUD and calculations. Use LangGraph for multi-step tasks that benefit from state, routing, review, and traceability.

Potential specialized workflows:

### A. Resume Processing Workflow
1. Validate file and permissions.
2. Extract text with PDF/DOCX parsers.
3. Clean and normalize text.
4. Call the selected model for structured extraction.
5. Validate output with Pydantic.
6. Save extracted profile and provenance.
7. Mark uncertain fields for recruiter review.
8. Record processing result and errors.

### B. Job Matching Workflow
1. Load job requirements and candidate profile within the same tenant.
2. Evaluate each requirement using available evidence.
3. Return evidence excerpts and source references.
4. Mark missing information as unknown.
5. Calculate transparent criteria coverage if configured.
6. Save result with model and prompt version.
7. Present for human review.

### C. Interview Preparation Workflow
1. Load approved job description.
2. Load relevant candidate profile fields.
3. Select interview round and question categories.
4. Generate questions and rubric in a strict schema.
5. Validate and persist draft.
6. Allow recruiter editing and approval.

### D. Recruiter Assistant Workflow
1. Authenticate user and resolve tenant.
2. Classify intent.
3. Select from explicitly allowed tools.
4. Validate tool arguments.
5. Apply permission checks in backend.
6. Ask for confirmation before write actions.
7. Execute approved action through normal service layer.
8. Return result and audit event.

### Potential agents / nodes
- Resume Extraction node
- Job Requirement Analysis node
- Evidence Matching node
- Interview Preparation node
- Communication Drafting node
- Recruitment Analytics node
- Supervisor/router node

The supervisor must not have unrestricted database access. Each tool must be narrowly scoped and permission checked.

---

## 8. Database design — initial entities

Design and document normalized relationships before implementation. Expected entities include:

- users
- organizations
- organization_members
- invitations
- jobs
- job_skills or structured job requirements
- candidates
- applications
- resumes / resume_files
- candidate_skills
- candidate_experiences
- candidate_education
- matching_runs
- matching_evidence
- interview_rounds
- interviews
- interview_questions
- interview_feedback
- communications
- activity_logs / audit_events
- ai_runs
- onboarding_records (later)

Important relationship principles:
- An organization owns its jobs and recruitment data.
- A candidate may have multiple applications.
- An application connects one candidate to one job.
- Resume files and parsing runs have explicit ownership and access scope.
- Matching results belong to an application/job-candidate context.
- Interview feedback belongs to an interview and its authorized interviewer.
- Every tenant-owned record must have an organization scope.
- Use foreign keys, indexes, constraints, timestamps, and soft-delete only where justified.
- Never rely on a frontend-supplied organization ID without verifying membership server-side.

Before coding, produce an ER diagram or Mermaid ER diagram in `docs/DATABASE_SCHEMA.md`.

---

## 9. API design expectations

Use versioned API routes, for example `/api/v1`.

Expected route groups:
- `/auth`
- `/organizations`
- `/members`
- `/jobs`
- `/public/jobs`
- `/applications`
- `/candidates`
- `/resumes`
- `/matching`
- `/interviews`
- `/communications`
- `/analytics`
- `/assistant`
- `/audit`

For every endpoint document:
- HTTP method and path.
- Authentication requirement.
- Required role/permission.
- Request schema.
- Response schema.
- Validation and error behavior.
- Tenant scope.
- Tests.

Do not expose internal database models directly as API contracts.

---

## 10. Security, privacy, and responsible AI

Treat resumes and candidate information as sensitive personal data.

Required controls:
- Secure password hashing; never store plaintext passwords.
- Secure session/token handling.
- Authorization checks on every protected backend operation.
- Tenant isolation tests.
- Validate file type, size, content, and storage path.
- Protect against path traversal and malicious uploads.
- Keep secrets in environment variables; never commit `.env`.
- Provide `.env.example` with placeholder values only.
- Restrict CORS to configured origins.
- Rate-limit public application and expensive AI endpoints where practical.
- Avoid leaking candidate information in error messages or logs.
- Add audit records for sensitive access and changes.
- Define data retention and deletion workflows.
- Obtain appropriate candidate notice/consent before processing applications.
- Minimize personal data sent to external AI providers.
- Check model-provider data handling and free-tier terms before sending real resumes.
- Use synthetic test resumes during development.
- Do not use real candidate data in demos, screenshots, or seed data.
- Do not train models on candidate resumes.
- Ensure human review for all consequential recruitment decisions.

---

## 11. UX and design direction

Build a polished, professional B2B SaaS product.

### Visual direction
- Clean, modern, trustworthy, enterprise-ready interface.
- Responsive desktop-first recruiter workspace, with mobile usability.
- Consistent spacing, typography, colors, and component patterns.
- Accessible contrast and keyboard navigation.
- Useful empty states, loading states, error states, and success feedback.
- Avoid excessive gradients, decorative cards, and generic AI-generated landing-page appearance.
- Use realistic synthetic data in development.

### Main application navigation
- Overview
- Jobs
- Candidates
- Applications / Pipeline
- Resume Intelligence
- Interviews
- AI Assistant
- Analytics
- Team & Settings

### Key screens
- Public landing page
- Sign up / login
- Organization setup
- Recruiter dashboard
- Job list and job editor
- Job details
- Candidate list
- Candidate profile
- Resume upload and processing status
- Matching evidence view
- Kanban pipeline
- Interview workspace
- Analytics dashboard
- Team and settings

Prioritize functional flows and usability over visual decoration.

---

## 12. Testing and quality standards

Required:
- Backend unit tests for services and validation.
- API integration tests.
- Authorization and tenant isolation tests.
- File upload security tests.
- AI structured-output validation tests using mocked model responses.
- Frontend component and critical flow tests.
- End-to-end tests for core MVP workflows where feasible.
- Linting, formatting, type checking, and migration checks.

Never make tests depend on paid AI calls. Mock model providers in automated tests. Provide deterministic fixtures and synthetic resumes.

Before marking a task complete:
1. Run relevant tests.
2. Run lint and type checks.
3. Verify the actual user flow.
4. Review authorization and tenant scope.
5. Update documentation and progress.
6. Report remaining limitations honestly.

---

## 13. Repository structure proposal

Use a monorepo unless the existing repository provides a strong reason otherwise.

```text
hireflow-ai/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/
│   ├── hooks/
│   ├── lib/
│   ├── types/
│   └── tests/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── permissions/
│   │   └── tests/
│   ├── alembic/
│   └── requirements.txt or pyproject.toml
├── ai_engine/
│   ├── providers/
│   ├── prompts/
│   ├── schemas/
│   ├── workflows/
│   ├── tools/
│   └── tests/
├── docs/
│   ├── PRD.md
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_DOCUMENTATION.md
│   ├── AI_AGENT_DESIGN.md
│   ├── SECURITY_PRIVACY.md
│   ├── DEVELOPMENT_ROADMAP.md
│   └── PROJECT_PROGRESS.md
├── scripts/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── README.md
├── PROJECT_CONTEXT.md
├── AGENTS.md
└── GEMINI.md
```

Adjust naming and structure to match framework conventions and actual implementation. Do not create empty folders or speculative abstractions without need.

---

## 14. Zero-budget operating rules

This is a hard requirement:
- Target ₹0 for development and initial deployment.
- Prefer open-source packages and local services.
- Prefer free-tier hosted AI APIs, after checking current quotas and terms.
- Use the user's available free API access from NVIDIA, Gemini, Groq, and other suitable providers; verify the current free quota, model availability, rate limits, data-use terms, and supported capabilities before integration.
- Keep the LLM layer provider-agnostic so providers can be added, removed, or switched without rewriting business logic.
- No paid API, paid hosting, paid database, paid email provider, paid domain, or paid IDE subscription may be assumed.
- Do not enable billing, enter payment details, or make a purchase.
- Do not silently switch to a paid model when free quota is exhausted.
- Provide graceful handling for quota/rate-limit errors.
- Provide mock AI mode so the application can be developed and tested without an API key.
- Do not use a large local LLM or require Ollama.
- Build and test locally first.
- Public deployment is a later milestone and must use currently available free plans only, with their limitations documented.
- If a feature cannot be delivered reliably at ₹0, defer it or provide a local/manual alternative and explain why.

---

## 15. Persistent project memory and development workflow

This document is the canonical project memory.

At the beginning of EVERY new development session:
1. Read `PROJECT_CONTEXT.md` completely.
2. Read `AGENTS.md` or `GEMINI.md` for tool-specific rules.
3. Read `docs/PROJECT_PROGRESS.md`.
4. Inspect the actual repository and Git status.
5. Identify the current milestone and unfinished tasks.
6. Do not assume a feature exists just because this document describes it.

After every meaningful implementation task:
1. Update `docs/PROJECT_PROGRESS.md` with completed work, files changed, tests run, and next tasks.
2. Update this `PROJECT_CONTEXT.md` if a product requirement, stack choice, architecture, or important decision changes.
3. Record significant decisions and reasons in `docs/DECISIONS.md` (create it when needed).
4. Keep `README.md` setup instructions accurate.
5. Do not overwrite or erase previous decisions without recording the change.

If context is missing, inspect the repository and documentation. Ask the user only when a decision materially affects product direction, cost, security, or architecture. Do not invent credentials, API keys, business rules, or user data.

---

## 16. Initial implementation instructions for the coding agent

When first given this project:
1. Inspect the current workspace and report whether it is empty or contains an existing project.
2. Do not delete or overwrite existing work.
3. Create or reconcile this `PROJECT_CONTEXT.md` as the first persistent artifact.
4. Create root `AGENTS.md` with universal engineering rules and a mandatory instruction to read `PROJECT_CONTEXT.md` and `docs/PROJECT_PROGRESS.md` before each task.
5. Create root `GEMINI.md` with Antigravity-specific entry instructions pointing to the same context and progress files.
6. Create the documentation files listed above, starting with PRD, architecture, schema, AI design, security, roadmap, and progress.
7. Confirm the selected stack and local setup plan. Flag any dependency or service that may incur cost.
8. Create the monorepo foundation and minimal runnable frontend/backend.
9. Implement Release 1 in small, testable milestones, starting with foundation and authentication/organization boundaries.
10. After each milestone, run checks, summarize changes, and update project memory.

Do not attempt to generate the entire platform in one response or one unreviewed batch. Work in small coherent increments, preserve a runnable state, and clearly state what is implemented versus planned.

---

## 17. Definition of success

The MVP is successful when a test organization can:
1. Register and create a workspace.
2. Invite or create authorized team members.
3. Create and publish a job.
4. Receive an application or upload a synthetic PDF/DOCX resume.
5. Parse the resume into a validated candidate profile.
6. Review extracted evidence and correct errors.
7. Compare the candidate with a job using explainable job-related criteria.
8. Manually move the application through the pipeline.
9. Generate and edit interview questions.
10. View basic recruitment analytics.
11. Demonstrate that another organization cannot access its records.
12. Run the entire local application without paid services.

**North-star principle:** Build a useful, trustworthy recruitment product—not merely an impressive AI demo. Accuracy, explainability, privacy, human control, and a reliable zero-cost development path are more important than adding agents for their own sake.


---

## 18. Public-First Product Experience, Google OAuth & Design System

*(Added 2026-12-27 — extends existing specification without removing prior requirements.)*

### Required User Journey (Public Landing Page First)
1. Any visitor opening `/` sees the **premium public HireFlow AI landing page** — never the internal dashboard.
2. Visitors explore product capabilities, workflow, AI human-in-the-loop architecture, security/responsible-AI commitments, FAQ, public job board (`/jobs`), privacy (`/privacy`), and terms (`/terms`).
3. Clicking **Get Started / Start Free / Sign In** navigates to `/register` or `/login`.
4. Users authenticate via **real Google OAuth 2.0** (Continue with Google) or standard email/password credentials (dev/local fallback).
5. First-time Google users without an organization complete **workspace onboarding** (`/onboarding`: create new organization OR accept an invitation token).
6. Returning authenticated users enter `/dashboard` directly while their session remains valid.
7. **Logout** clears the session, writes an audit event, and returns the user to the public landing page (`/`).

### Mandatory Landing Page Sections
1. Sticky navigation bar (brand mark, Product, Features, How It Works, Security, FAQ, Sign In, Get Started).
2. Hero section with concise headline, primary/secondary CTA, and realistic synthetic product dashboard preview.
3. Problem & solution section.
4. Features section (AI Resume Intelligence, AI Resume Parsing, Explainable Candidate Matching, Recruitment Pipeline, AI Interview Assistant, Communication Automation, Recruitment Analytics, AI Recruiter Assistant).
5. How It Works (6 clear steps from job creation to tracking hiring progress).
6. AI-powered recruitment section (specialized workflows & human-in-the-loop control).
7. Interactive product preview (realistic synthetic data, zero fake claims).
8. Security & responsible AI section (candidate privacy, human review, no unsupported compliance claims).
9. Interactive FAQ section.
10. Final CTA section.
11. Professional footer (About, Features, Privacy Policy, Terms & Conditions, Contact info when configured).

**Integrity rule:** Never fabricate customer logos, testimonials, user counts, success rates, awards, or unverified statistics/certifications.

### Google OAuth Architecture
- Direct **Google OAuth 2.0 Authorization Code flow** in FastAPI (`/api/v1/auth/google/start` → Google → `/api/v1/auth/google/callback` → `/auth/callback`).
- CSRF-protected signed `state` token; server-to-server code exchange; `email_verified` required; client secret strictly backend-only.
- Setup instructions & redirect URIs maintained in [`docs/GOOGLE_OAUTH_SETUP.md`](./docs/GOOGLE_OAUTH_SETUP.md).
- Zero fake authentication; if OAuth keys are unset, surface an honest configuration state.

### UI/UX Governance & Design System
- Specialized development role: [`docs/agents/UI_UX_AGENT.md`](./docs/agents/UI_UX_AGENT.md).
- Living design tokens & component rules: [`docs/DESIGN_SYSTEM.md`](./docs/DESIGN_SYSTEM.md).
- Motion library: `framer-motion` wrapped in `<MotionConfig reducedMotion="user">` for accessible, restrained interactions.
- Quality references (never templates to copy): Linear, Stripe, Notion, Ramp. Avoid generic AI gradient/blob aesthetics.


---

## 19. Official Brand Identity Update — SmartHire

*(Added 2026-12-27 — official product rebrand approved by project owner; prior historical entries preserved above.)*

- **Official Brand Name:** **SmartHire** (do **not** append "AI" to the brand name; AI is a core product capability).
- **Official Tagline:** *Hire Smarter. Grow Faster.*
- **Visual Direction:** Premium Minimal — **Dark Forest Green (`#173B32`)**, **Deep Evergreen (`#102B25`)**, **Warm Ivory (`#F5F1E8`)**, **Sage Green (`#A8B8A7`)**, and restrained **Antique Brass (`#B79A62`)**.
- **Logo System:** Geometric architectural **SH monogram** vector SVGs under `frontend/public/brand/` (`smarthire-logo.svg`, `smarthire-logo-light.svg`, `smarthire-logo-dark.svg`, `smarthire-logo-mono.svg`, `smarthire-symbol.svg`, `smarthire-icon.svg`, `smarthire-favicon.svg`) and shared `BrandLogo` React component.
- **Note on Repository Path:** Existing repo folder (`hireflow-ai/`) and technical env/package history are intentionally preserved to avoid breaking existing tooling or git history.
- **Complete Design Spec:** [`docs/DESIGN_SYSTEM.md`](./docs/DESIGN_SYSTEM.md) and [`docs/agents/UI_UX_AGENT.md`](./docs/agents/UI_UX_AGENT.md).


---

## 20. Updated Multi-LLM Model Catalog & Dynamic Discovery

*(Added 2026-12-27 — extends Section 5 and `ADR-010`.)*

- **Default Provider:** Remains `AI_PROVIDER=mock` (₹0, zero API keys, no automatic paid fallbacks).
- **Official Base URLs:**
  - Gemini: `https://generativelanguage.googleapis.com/v1beta` (`gemini-3.8-flash` default; `gemini-helium` documented as paid-standard / lightweight testing).
  - Groq: `https://api.groq.com/openai/v1` (`openai/gpt-oss-20b` default; `openai/gpt-oss-120b` available).
  - NVIDIA NIM: `https://integrate.api.nvidia.com/v1` (`nvidia/nemotron-3.5-lightning-30b-a3b` default; `deepseek-ai/deepseek-v4-flash` and `meta/llama-3.3-70b-instruct` available; non-commercial dev/prototyping only).
- **Dynamic Model Discovery:** TTL-cached (`AI_MODEL_DISCOVERY_CACHE_TTL_SECONDS=3600`), never called per inference request, never auto-substitutes an unavailable model.
- **Per-Task Routing:** Individual env vars override `AI_TASK_ROUTES_JSON` for resume extraction, job analysis/JD drafting, matching, interviews, communications, recruiter assistant, and analytics.
- Full table & update procedure: [`docs/AI_AGENT_DESIGN.md`](./docs/AI_AGENT_DESIGN.md) and `ADR-014` in [`docs/DECISIONS.md`](./docs/DECISIONS.md).
