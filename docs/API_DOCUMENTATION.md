# API Documentation — HireFlow AI (`/api/v1`)

> **Base URL (local):** `http://localhost:8000/api/v1`
> **OpenAPI / Swagger UI (local):** `http://localhost:8000/docs`
> **Auth:** `Authorization: Bearer <access_token>` (JWT)
> **Content Type:** `application/json` (except multipart uploads in Phase 2)

---

## 1. Conventions

- **Pagination:** List endpoints accept `?page=1&page_size=20` (max `100`) and return:
  ```json
  { "items": [], "total": 0, "page": 1, "page_size": 20, "total_pages": 0 }
  ```
- **Error Format:** Consistent JSON errors:
  ```json
  { "detail": "Human-readable message", "code": "ERROR_CODE" }
  ```
- **Tenant Isolation:** Authenticated endpoints derive `organization_id` strictly from the verified JWT's active organization claim cross-checked against `organization_members`. Request bodies never override `organization_id`.
- **Role Hierarchy:**
  - `owner`: full workspace access.
  - `admin`: workspace settings, team invites, all recruitment ops.
  - `recruiter`: jobs, candidates, applications, resumes, matching, interviews, comms, analytics.
  - `interviewer`: assigned interviews, permitted candidate summaries, feedback submission.

---

## 2. Endpoint Status Matrix

### Health
| Method | Path | Auth | Status | Description |
|---|---|---|---|---|
| `GET` | `/health` | Public | **Phase 1** | Liveness check + active AI provider mode (no secrets) |

### Auth (`/api/v1/auth`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/auth/config` | Public | — | **Implemented** | Returns `google_oauth_enabled` (never leaks secrets) |
| `POST` | `/auth/register` | Public | — | **Implemented** | Create user + organization + owner membership; return JWT & context |
| `POST` | `/auth/login` | Public | — | **Implemented** | Authenticate email/password; return JWT & context |
| `GET` | `/auth/google/start` | Public | — | **Implemented** | Redirects `302` to Google OAuth 2.0 consent screen with signed CSRF `state` |
| `GET` | `/auth/google/callback` | Public | — | **Implemented** | Verifies `state`, exchanges code server-side, routes via `#token=...&next=/dashboard\|/onboarding` |
| `GET` | `/auth/onboarding/me` | Bearer (onboarding) | Any | **Implemented** | Fetch verified profile during first-time workspace setup |
| `POST` | `/auth/onboarding/organization` | Bearer (onboarding) | Any | **Implemented** | Create organization workspace for verified first-time user |
| `POST` | `/auth/onboarding/accept-invite` | Bearer (onboarding) | Any | **Implemented** | Join organization via pending hashed invitation token matching user email |
| `GET` | `/auth/me` | Bearer | Any | **Implemented** | Return current user, active org, role, memberships |
| `POST` | `/auth/logout` | Bearer | Any | **Implemented** | Stateless ack + audit log entry (client clears token and returns to `/`) |
| `POST` | `/auth/password-reset/request` | Public | — | Planned (R2) | Request reset link (local sandbox) |

### Organizations & Members (`/api/v1/organizations`, `/api/v1/members`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/organizations/current` | Bearer | Any | **Implemented** | Active org settings; custom SMTP metadata redacted for non-admin roles (`OrganizationSummary.for_role()`) |
| `PATCH` | `/organizations/current` | Bearer | owner, admin | **Implemented** | Update org profile, `autopilot_enabled`, `email_sender_name`, `email_reply_to`, and encrypted custom SMTP settings (`403` for recruiter/interviewer) |
| `POST` | `/organizations/current/email/test` | Bearer | owner, admin | **Implemented** | Send test email using resolved org config (`custom_smtp` → `platform_smtp` → `sandbox`; `403` for recruiter/interviewer) |
| `GET` | `/members` | Bearer | Any | **Phase 1** | List organization members |
| `GET` | `/members/invitations` | Bearer | owner, admin | **Phase 1** | List pending invitations |
| `POST` | `/members/invitations` | Bearer | owner, admin | **Phase 1** | Create invitation (returns safe dev invite token once) |
| `PATCH` | `/members/{member_id}/role` | Bearer | owner, admin | **Implemented** | Update member role (protects last owner) |
| `DELETE` | `/members/{member_id}` | Bearer | owner, admin | **Implemented** | Soft-deactivate member (`is_active=false`; blocks self & last owner) |
| `POST` | `/members/{member_id}/reactivate` | Bearer | owner, admin | **Implemented** | Reactivate previously deactivated member + audit log |
| `POST` | `/members/invitations/{invite_id}/revoke` | Bearer | owner, admin | **Implemented** | Revoke pending invitation (`status=revoked`) + audit log |

### Jobs (`/api/v1/jobs`, `/api/v1/public/jobs`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/jobs` | Bearer | Any | **Phase 1** | List org jobs (filter `status`, `department`, `work_mode`, `search`, paginate) |
| `POST` | `/jobs` | Bearer | owner, admin, recruiter | **Phase 1** | Create draft/published job with structured `requirements` |
| `GET` | `/jobs/{job_id}` | Bearer | Any | **Implemented** | Get single job + structured requirements + application count |
| `GET` | `/jobs/{job_id}/rediscover-candidates` | Bearer | owner, admin, recruiter | **Implemented** | Semantic talent rediscovery over unlinked past org candidates (`embedding_vector`, `shared_skills`) |
| `PATCH` | `/jobs/{job_id}` | Bearer | owner, admin, recruiter | **Phase 1** | Update job fields and/or replace structured requirements |
| `POST` | `/jobs/{job_id}/status` | Bearer | owner, admin, recruiter | **Phase 1** | Transition status (`draft`, `published`, `paused`, `closed`, `archived`) |
| `DELETE` | `/jobs/{job_id}` | Bearer | owner, admin | **Phase 1** | Archive/delete draft job |
| `GET` | `/public/jobs` | Public | — | **Phase 1** | List published jobs (no internal org notes) |
| `GET` | `/public/jobs/{job_id}` | Public | — | **Phase 1** | View published job detail & requirements |

### Candidates (`/api/v1/candidates`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/candidates` | Bearer | owner, admin, recruiter | **Implemented** | List org candidates (`search`, `location`, `min_experience`, `max_experience`, `skill`, `consent_only`, paginate) |
| `GET` | `/candidates/export` | Bearer | owner, admin | **Implemented** | Privacy-safe CSV export (omits email/phone/resume; formula-injection safe; audit logged) |
| `POST` | `/candidates` | Bearer | owner, admin, recruiter | **Phase 1** | Create candidate manually (synthetic/recruiter entry) |
| `GET` | `/candidates/{candidate_id}` | Bearer | owner, admin, recruiter | **Phase 1** | Get candidate profile + applications + activity |
| `PATCH` | `/candidates/{candidate_id}` | Bearer | owner, admin, recruiter | **Phase 1** | Update candidate details (sets `manually_edited=true`) |
| `DELETE` | `/candidates/{candidate_id}` | Bearer | owner, admin | **Phase 1** | Delete candidate & audit event (privacy erasure) |

### Applications & Pipeline (`/api/v1/applications`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/applications` | Bearer | owner, admin, recruiter | **Phase 1** | List applications (filter `job_id`, `stage`, `candidate_id`) |
| `POST` | `/applications` | Bearer | owner, admin, recruiter | **Phase 1** | Link candidate to job |
| `PATCH` | `/applications/{app_id}/stage` | Bearer | owner, admin, recruiter | **Phase 1** | Human stage transition + optional reason + audit log |
| `PATCH` | `/applications/{app_id}/notes` | Bearer | owner, admin, recruiter | **Phase 1** | Update recruiter notes |
| `POST` | `/public/jobs/{job_id}/apply` | Public | — | Planned (Phase 2) | Public application with consent & resume |

### Analytics (`/api/v1/analytics`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/analytics/overview` | Bearer | owner, admin, recruiter | **Implemented** | Org-scoped KPIs, pipeline stage breakdown, jobs summary, recent activity |
| `GET` | `/analytics/detailed` | Bearer | owner, admin, recruiter | **Implemented** | Funnel conversion, time-in-stage, time-to-hire, daily trend (`?days=14`), top jobs & `ai_runs` usage metering |

### Onboarding Records (`/api/v1/onboarding-records`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/onboarding-records` | Bearer | owner, admin, recruiter | **Implemented** | List org onboarding records with checklist & offer draft |
| `POST` | `/onboarding-records` | Bearer | owner, admin, recruiter | **Implemented** | Initialize onboarding from a `selected` application (`409` if not selected or duplicate) |
| `PATCH` | `/onboarding-records/{record_id}` | Bearer | owner, admin, recruiter | **Implemented** | Update joining date, status, checklist items, or internal offer draft |

### AI Engine (`/api/v1/ai`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/ai/providers` | Bearer | owner, admin, recruiter | **Implemented** | Registered provider readiness, free-tier notes, privacy warnings, and task routing map (never leaks API keys) |
| `GET` | `/ai/providers/{provider_name}/models` | Bearer | owner, admin, recruiter | **Implemented** | TTL-cached dynamic model discovery & configured model validation (`?refresh=false`, metadata only) |
| `GET` | `/ai/embeddings` | Bearer | owner, admin, recruiter | **Implemented** | Embedding provider readiness (`mock`, `gemini-embedding-001`, `nvidia/nemotron-3.5-embed-8b`; never leaks keys) |
| `GET` | `/ai/runs` | Bearer | owner, admin, recruiter | **Implemented** | Paginated, tenant-scoped `ai_runs` execution metadata log |

### Resumes, Matching & Public Apply (`/api/v1/resumes`, `/api/v1/matching`, `/api/v1/public/jobs/{id}/apply`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/resumes` | Bearer | owner, admin, recruiter | **Implemented** | List org resumes (`?candidate_id=`) |
| `POST` | `/resumes/upload` | Bearer | owner, admin, recruiter | **Implemented** | Safe PDF/DOCX multipart upload, magic-byte validation, text extraction, optional auto-parse |
| `POST` | `/resumes/bulk-upload` | Bearer | owner, admin, recruiter | **Implemented** | Batch upload (up to 50 PDF/DOCX files) with partial failure isolation, auto-parse, match & evidence-sorted triage |
| `GET` | `/resumes/{resume_id}` | Bearer | owner, admin, recruiter | **Implemented** | Parsed profile, provenance skills/experience/education, raw extracted text, AI snapshot |
| `POST` | `/resumes/{resume_id}/parse` | Bearer | owner, admin, recruiter | **Implemented** | Re-run structured parsing via centralized `LLMRouter` |
| `DELETE` | `/resumes/{resume_id}` | Bearer | owner, admin | **Implemented** | Delete disk blob and resume record + audit event |
| `POST` | `/matching/applications/{application_id}/run` | Bearer | owner, admin, recruiter | **Implemented** | Run explainable requirement matching & deterministic coverage calculation |
| `GET` | `/matching/applications/{application_id}` | Bearer | owner, admin, recruiter | **Implemented** | List matching runs and requirement evidence items |
| `POST` | `/public/jobs/{job_id}/apply` | Public | — | **Implemented** | Public application with required `consent_given=true` and resume PDF/DOCX upload |

### Interviews & AI Assistant (`/api/v1/interviews`, `/api/v1/assistant`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/interviews` | Bearer | Any | **Implemented** | List org interviews with questions & human feedback |
| `POST` | `/interviews` | Bearer | owner, admin, recruiter | **Implemented** | Schedule interview round with timezone & editable invite draft |
| `GET` | `/interviews/{interview_id}` | Bearer | Any | **Implemented** | Get single interview, draft questions, and feedback |
| `PATCH` | `/interviews/{interview_id}` | Bearer | owner, admin, recruiter | **Implemented** | Reschedule date/time, update meeting link/duration/timezone/status, refresh invite draft |
| `PATCH` | `/interviews/{interview_id}/status` | Bearer | owner, admin, recruiter | **Implemented** | Transition status (`scheduled`, `completed`, `cancelled`, `rescheduled`) |
| `POST` | `/interviews/{interview_id}/generate-questions` | Bearer | owner, admin, recruiter | **Implemented** | Draft technical/behavioral/HR questions grounded in evidence gaps (`is_approved=false`) |
| `PATCH` | `/interviews/{interview_id}/questions/{question_id}` | Bearer | owner, admin, recruiter | **Implemented** | Edit or approve a draft question |
| `POST` | `/interviews/{interview_id}/feedback` | Bearer | Any | **Implemented** | Submit human interviewer feedback (separate from AI drafts) |
| `POST` | `/assistant/chat` | Bearer | owner, admin, recruiter | **Implemented** | Multi-step LangGraph recruiter agent with allowlisted tenant-scoped tools, `agent_steps` trace & human confirmation guardrail |
| `POST` | `/assistant/draft-job` | Bearer | owner, admin, recruiter | **Implemented** | Draft inclusive JD + structured requirements (never auto-published) |
| `GET` | `/assistant/compare?job_id=...` | Bearer | owner, admin, recruiter | **Implemented** | Side-by-side candidate evidence comparison matrix |

### Candidate Communications (`/api/v1/communications`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/communications/email-config` | Bearer | owner, admin, recruiter | **Implemented** | Org-aware email status (`mode`: `custom_smtp` / `platform_smtp` / `sandbox`, `from_name`, `from_email`, `reply_to`; never exposes passwords or SMTP host) |
| `GET` | `/communications` | Bearer | owner, admin, recruiter | **Implemented** | List org communication drafts (filter `application_id`, `comm_status`) |
| `POST` | `/communications/draft` | Bearer | owner, admin, recruiter | **Implemented** | Generate editable draft via `LLMRouter` (`AITask.COMMUNICATION_DRAFT`, optional interview link) |
| `PATCH` | `/communications/{comm_id}` | Bearer | owner, admin, recruiter | **Implemented** | Edit subject/body; resets approval so revised copy must be re-approved (`409` if locked) |
| `POST` | `/communications/{comm_id}/approve` | Bearer | owner, admin, recruiter | **Implemented** | Explicit human approval gate required before copying or sending |
| `POST` | `/communications/{comm_id}/send` | Bearer | owner, admin, recruiter | **Implemented** | 1-click send via stdlib SMTP (or `sent_sandbox` default); returns `409` unless approved |
| `POST` | `/communications/{comm_id}/mark-sent` | Bearer | owner, admin, recruiter | **Implemented** | Log `copied` or `sent_sandbox` delivery (`409` if not approved) |
| `DELETE` | `/communications/{comm_id}` | Bearer | owner, admin | **Implemented** | Delete communication draft + audit event |

### Audit (`/api/v1/audit`)
| Method | Path | Auth | Role | Status | Description |
|---|---|---|---|---|---|
| `GET` | `/audit/logs` | Bearer | owner, admin, recruiter | **Phase 1** | Paginated audit trail for active org |

### Phase 2–4 Planned Route Groups
- `/resumes`: PDF/DOCX upload, status polling, text extraction, AI parsing trigger, human correction.
- `/matching`: Trigger explainable job-relevance matching run, fetch requirement evidence breakdown.
- `/interviews`: Schedule interviews, generate AI questions & rubrics, submit human feedback.
- `/communications`: Draft, edit, approve, and log candidate messages.
- `/assistant`: Conversational AI recruiter assistant with read-only tools first and explicit human confirmation for write actions.

---

## 3. Core Request/Response Validation Highlights

- **Password Policy (Register):** Minimum 8 characters, at least 1 letter and 1 digit.
- **Email Normalization:** Trimmed and lowercased on both register, login, and candidate creation.
- **Job Stage/Status Validation:** Strict `Literal` / `Enum` values; invalid transitions return `400 Bad Request` or `422 Unprocessable Entity`.
- **Duplicate Application Guard:** Submitting an existing `(job_id, candidate_id)` returns `409 Conflict`.
- **Cross-Tenant Access:** Accessing another organization's resource ID returns `404 Not Found` (avoiding existence disclosure).
