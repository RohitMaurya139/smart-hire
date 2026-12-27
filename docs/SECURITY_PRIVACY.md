# Security, Privacy & Responsible AI — HireFlow AI

> **Core Standard:** Treat all candidate resumes and personal data as sensitive personal information.
> **Target Jurisdiction Readiness:** India (Digital Personal Data Protection Act principles: notice, consent, purpose limitation, data minimization, erasure) + global-ready baseline.
> **Source of Truth:** [`../PROJECT_CONTEXT.md`](../PROJECT_CONTEXT.md)

---

## 1. Authentication & Authorization Controls

- **Password Storage:** Salted strong password hashing (`bcrypt` via `passlib` / `bcrypt` directly — compatible with Python 3.12+ without deprecation pitfalls). Plaintext passwords are never stored, returned, or logged.
- **Session Tokens:** Signed JWT (`HS256` with environment-configured `JWT_SECRET_KEY`, explicit expiration `exp`, issued-at `iat`, subject `sub`, active organization `org_id`).
- **Production Hardening Note:** Local MVP uses Bearer JWT for straightforward dev/testing across `localhost:3000` and `localhost:8000`. Prior to public deployment, evaluate `HttpOnly`, `Secure`, `SameSite=Lax` cookies with CSRF protection.
- **Backend RBAC:** Every protected route checks user authentication, active organization membership, and role permission server-side (`owner`, `admin`, `recruiter`, `interviewer`). Frontend hiding is purely UX.
- **Last-Owner Protection:** An organization cannot demote or remove its last active `owner`.

## 2. Multi-Tenant Isolation

- Every tenant-owned record carries `organization_id`.
- Requests never accept an untrusted `organization_id` from request payloads to override tenant scope.
- Repository methods require `organization_id` as an explicit parameter.
- Cross-tenant resource lookups return `404 Not Found` (preventing ID enumeration across tenants).
- Automated pytest suite explicitly asserts tenant isolation between Org A and Org B on jobs, candidates, applications, analytics, and audit logs.

## 3. File Upload Security (Phase 2)

- Allowlist only `.pdf` and `.docx` extensions.
- Verify MIME type **and** file magic bytes/archive structure (`%PDF-` header for PDF; valid ZIP containing `word/document.xml` for DOCX).
- Enforce maximum upload size (default 5 MB, configurable via env).
- Reject password-protected/encrypted or malformed files gracefully.
- Generate random UUID storage keys (`storage/{org_id}/{uuid}.pdf`) — never construct paths from user filenames (`pathlib.resolve()` prefix check guards against path traversal).
- Never execute uploaded files; serve downloads only through authenticated endpoints with `Content-Disposition: attachment`.

## 4. Secrets, Configuration & CORS

- All secrets loaded from environment variables (`.env` locally, gitignored).
- `.env.example` contains placeholder values only.
- AI provider API keys exist **exclusively** in backend/ai_engine environments — never prefixed with `NEXT_PUBLIC_`.
- Per-workspace Custom SMTP passwords (`organizations.custom_smtp_password_encrypted`) are encrypted at rest with **Fernet** (`backend/app/core/crypto.py`, optional `SMTP_ENCRYPTION_KEY`), never returned in API responses (only `custom_smtp_password_set: bool`), never logged in `activity_logs`, and **restricted strictly to `owner` and `admin`** for both writes (`PATCH /organizations/current`, `POST /organizations/current/email/test`) and metadata reads (`OrganizationSummary.for_role()` redacts host/username/from/password_set for `recruiter` and `interviewer`).
- CORS restricted to explicit `CORS_ORIGINS` list (default `http://localhost:3000`).
- Error handlers return sanitized messages without stack traces, SQL fragments, or PII in production mode.

## 5. Logging, Auditability & Data Minimization

- Structured logs exclude: passwords, JWTs, API keys, invite tokens, raw resume text, phone numbers, and candidate emails.
- `activity_logs` records security-relevant actions: `user_registered`, `user_logged_in`, `member_invited`, `member_role_updated`, `job_created`, `job_status_changed`, `candidate_created`, `candidate_updated`, `candidate_deleted`, `application_created`, `application_stage_changed`.
- `ai_runs` stores provider, model, prompt version, latency, token counts, and sanitized status/errors.
- **Development Data Rule:** Use synthetic candidates and resumes exclusively for development, seed scripts, tests, demos, and screenshots.

## 6. External AI Provider Privacy Rules

- Do **not** send real candidate resumes to an external AI provider without:
  1. Clear candidate notice and recorded consent (`consent_given`, `consent_at`, `consent_version`).
  2. Reviewing the provider's current free-tier data-usage/training policies (some free tiers may use submitted data for model improvement!).
  3. Minimizing unnecessary personal identifiers where feasible before sending text to external LLMs.
- Never train custom models on candidate resumes.

## 7. Data Retention & Deletion

- Organizations configure `retention_days` in Settings (default e.g. `365` days).
- Deleting a candidate executes a clean erasure workflow (removing candidate profile, applications, and in Phase 2 resume disk blobs + parsed tables + matching evidence) and logs an anonymized `candidate_deleted` audit event without storing the deleted candidate's PII.
- Future Release 2/3 adds automated retention sweep reminders for HR admins.

## 8. Responsible AI Checklist

- [ ] No autonomous hire/reject/hide actions.
- [ ] No protected-trait fields in database scoring/matching schemas.
- [ ] `"not_found"` distinct from negative capability claim.
- [ ] Provenance excerpt shown alongside AI evidence.
- [ ] Original AI extraction preserved separately from human edits.
- [ ] Every AI output clearly labeled as AI-assisted and editable by a human.
