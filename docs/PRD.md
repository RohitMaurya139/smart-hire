# Product Requirements Document (PRD) — HireFlow AI

> **Tagline:** Hire Smarter. Screen Faster. Build Better Teams.
> **Category:** Multi-tenant AI-powered ATS & Recruitment Workflow Automation SaaS
> **Primary Market:** India (SMBs, startups, recruitment & staffing agencies) → Global expansion
> **Budget Target:** ₹0 development & initial deployment
> **Source of Truth:** [`../PROJECT_CONTEXT.md`](../PROJECT_CONTEXT.md)

---

## 1. Problem Statement

Indian SMBs, startups, and small recruitment agencies frequently manage hiring across scattered spreadsheets, email threads, WhatsApp forwards, and local folders of PDF/DOCX resumes. This leads to:

- Lost applications and slow candidate screening.
- Inconsistent evaluation criteria across interviewers.
- Unauditable hiring decisions and missed follow-ups.
- High administrative overhead for small HR teams.

Generic "AI resume scorer" demos fail in practice because they act as opaque black boxes, invent candidate facts, introduce bias risks, and lack real ATS operational workflows.

## 2. Product Vision & Goals

Provide a centralized, trustworthy, zero-budget-friendly recruitment workspace that combines real ATS operations with **explainable, human-controlled AI assistance**.

### Core Goals

1. Centralize job openings, applications, resumes, candidate profiles, interviews, communications, and analytics in one multi-tenant workspace.
2. Convert unstructured PDF/DOCX resumes into validated, provenance-backed structured profiles with human editing.
3. Produce requirement-by-requirement, evidence-backed matching breakdowns (never opaque pass/fail scores).
4. Keep every hiring decision (shortlist, select, reject) explicitly under human recruiter control.
5. Enforce strict organization-level tenant isolation, RBAC, and candidate privacy safeguards.

### Explicit Non-Goals (Out of Scope for MVP)

- Autonomous hiring, rejecting, or hiding candidates without human action.
- Protected-trait inference (age, gender, religion, caste, ethnicity, disability, marital status, photo analysis) or "personality / culture-fit" scoring.
- Video/voice AI interviewing or proctoring.
- Full enterprise HRMS, payroll, or biometric attendance.
- Paid third-party integrations (calendar sync, transactional email providers, paid LLM tiers) before a budget exists.
- Collecting sensitive government identity documents in the MVP.

## 3. Target Personas & Roles

| Role | Primary Needs | Access Scope |
|---|---|---|
| **Organization Owner / Admin** | Set up workspace, invite team, manage roles, data retention, oversee hiring | Full organization scope |
| **Recruiter / HR Manager** | Publish jobs, review resumes & evidence, run pipeline, schedule interviews, draft comms, view analytics | Organization jobs/candidates/analytics (no destructive org billing/owner transfer) |
| **Interviewer** | Review assigned candidates/interviews, use structured rubrics, submit feedback | Assigned interviews and permitted candidate info only |
| **Candidate / Applicant** | Browse public jobs, apply with resume + consent, check status (future), request deletion | Public job board + own application actions |
| **Platform Super Admin** | Platform health & operational support | No routine unrestricted resume access; exceptional access audited |

## 4. The 12 Product Modules

| # | Module | Release | Priority | Summary |
|---|---|---|---|---|
| 1 | Authentication & Organization Workspaces | R1 (M1) | P0 | Register, login, logout, password reset, org creation, invitations, RBAC, tenant isolation |
| 2 | Job Management | R1 (M1) | P0 | Full CRUD, draft/publish/pause/close/archive, structured required/preferred requirements, AI JD draft (human-approved) |
| 3 | Candidate Applications & Resume Ingestion | R1 (M2) | P0 | Public job apply form, recruiter single/bulk PDF & DOCX upload, strict validation, duplicate detection (manual review) |
| 4 | Resume Parsing & Candidate Profiles | R1 (M2) | P0 | Strict Pydantic extraction, provenance, never hallucinate, separate AI-original vs human-edited fields |
| 5 | Explainable Job-Relevance Matching | R1 (M2) | P0 | Requirement-by-requirement evidence excerpts, `evidence_found` / `not_found` / `needs_verification`, configurable weights, model/prompt versioning |
| 6 | Candidate Management & ATS Pipeline | R1 (M1/M4) | P0 | Filters, search, sorting, Kanban stages (`applied`, `screening`, `shortlisted`, `interview`, `selected`, `rejected`, `withdrawn`), notes, audit timeline |
| 7 | AI Interview Assistant | R1/R2 (M3) | P1 | Technical/behavioral/HR questions, difficulty & round config, rubrics, follow-ups, interviewer feedback separation |
| 8 | Interview Scheduling | R2 (M4) | P1 | Date/time/timezone/duration/round/interviewer, states (`scheduled`, `completed`, `cancelled`, `rescheduled`), copyable invite text |
| 9 | Candidate Communication | R2 (M4) | P1 | AI-drafted confirmations, invites, reminders, status updates; human edit & approval; copy/sandbox send; audit log |
| 10 | Recruitment Analytics | R1/R2 (M5) | P1 | Active jobs, stage funnel, conversion rates, interviews, human selections, time-in-stage, time-to-hire, safe AI summaries |
| 11 | AI HR / Recruiter Assistant | R2 (M3) | P1 | Tool-using assistant; read-only tools first; explicit human confirmation for any write action; tenant-isolated |
| 12 | Onboarding | R3 | P2 | Post-selection joining date, checklist, task progress, offer letter drafts (no sensitive ID collection in MVP) |

## 5. Key Functional Requirements (MVP — Release 1)

### FR-1: Auth & Tenant Isolation
- Users register with email, full name, password, and initial organization name.
- First user becomes `owner` of the newly created organization.
- Passwords hashed securely; JWT access tokens issued with expiration and secret from environment.
- Every tenant-owned API request resolves the active organization from verified membership — never blindly trusting a header or body `organization_id`.

### FR-2: Jobs
- Organizations create, edit, filter, publish, pause, close, and archive jobs.
- Jobs store structured metadata (title, department, location, work mode, employment type, experience min/max, salary min/max optional, currency defaulting to `INR`, status, closing date) plus structured `job_requirements` (category, text, importance `required`/`preferred`, weight).
- Only `published` jobs appear on public endpoints `/api/v1/public/jobs`.

### FR-3: Candidates & Applications
- Candidates can be created manually by recruiters (M1), uploaded via resume (M2), or created via public application form (M2).
- One candidate may apply to multiple jobs; `(organization_id, job_id, candidate_id)` is unique per active application.
- Pipeline stage transitions are always human-triggered, validated against allowed stages, and recorded in `activity_logs`.

### FR-4: Resume Intelligence (M2)
- Only PDF and DOCX files accepted, validated by extension, MIME type, size limit (default 5 MB), and file magic bytes/structure.
- Text extraction runs locally via open-source Python libraries (`pypdf`/`pdfplumber` and `python-docx`).
- AI extraction uses `ai_engine` provider abstraction with strict Pydantic schema and `mock` fallback.

### FR-5: Explainable Matching (M2)
- Compares one candidate profile against one job's structured requirements.
- Outputs per-requirement evidence status (`evidence_found`, `not_found`, `needs_verification`), verbatim excerpt/source ref, and uncertainty notes.
- Stores `provider`, `model`, `prompt_version`, criteria snapshot, and timestamp.

## 6. Non-Functional Requirements

- **Security:** RBAC, tenant isolation tests, parameterized SQL (ORM), CORS allowlist, file upload safety, no PII in logs.
- **Reliability:** Graceful handling of LLM timeouts/rate limits; key-free `mock` mode always functional.
- **Explainability:** Every AI output displays source evidence and human-override status.
- **Accessibility & UX:** Clean desktop-first responsive B2B layout, keyboard-friendly forms, clear loading/empty/error states, WCAG-conscious contrast.
- **Performance:** Paginated list endpoints (default 20, max 100), indexed foreign keys and tenant keys.
- **Cost:** Runs 100% locally at ₹0; future cloud hosting constrained to verified free tiers.

## 7. MVP Acceptance Criteria

The MVP is complete when a test workspace can:
1. Register and create an organization workspace.
2. Invite/add authorized team members and enforce roles.
3. Create, edit, and publish a job with structured requirements.
4. Receive a public application or upload a synthetic PDF/DOCX resume.
5. Parse the resume into a validated structured candidate profile.
6. Review provenance/evidence and manually edit parsed fields.
7. Compare candidate vs. job with explainable requirement coverage.
8. Move applications manually across pipeline stages with audit trail.
9. Generate & edit interview questions and rubrics.
10. View accurate organization-scoped recruitment analytics.
11. Verify via automated tests that Organization B cannot access Organization A's records.
12. Run locally with ₹0 spend and zero required paid API keys.
