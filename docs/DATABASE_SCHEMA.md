# Database Schema Design — HireFlow AI

> **Primary Database:** PostgreSQL 16 (pgvector enabled later only when semantic search is added)
> **ORM & Migrations:** SQLAlchemy 2.x + Alembic
> **ID Strategy:** UUIDv4 stored as `UUID` (PostgreSQL) / portable `CHAR(36)` string for SQLite tests
> **Timestamps:** UTC `TIMESTAMPTZ` (`created_at`, `updated_at`)

---

## 1. Mermaid Entity-Relationship Diagram

```mermaid
erDiagram
    organizations ||--o{ organization_members : has
    users ||--o{ organization_members : belongs_to
    organizations ||--o{ invitations : sends
    organizations ||--o{ jobs : owns
    jobs ||--o{ job_requirements : defines
    organizations ||--o{ candidates : manages
    organizations ||--o{ applications : scopes
    jobs ||--o{ applications : receives
    candidates ||--o{ applications : submits
    candidates ||--o{ resume_files : uploads
    candidates ||--o{ candidate_skills : lists
    candidates ||--o{ candidate_experiences : has
    candidates ||--o{ candidate_education : has
    applications ||--o{ matching_runs : evaluated_by
    matching_runs ||--o{ matching_evidence : contains
    job_requirements ||--o{ matching_evidence : references
    applications ||--o{ interviews : schedules
    interviews ||--o{ interview_questions : uses
    interviews ||--o{ interview_feedback : collects
    applications ||--o{ communications : logs
    organizations ||--o{ activity_logs : records
    organizations ||--o{ ai_runs : tracks
    applications ||--o| onboarding_records : transitions_to

    users {
        uuid id PK
        string email UK
        string full_name
        string password_hash
        boolean is_active
        boolean is_super_admin
        timestamp last_login_at
        timestamp created_at
        timestamp updated_at
    }

    organizations {
        uuid id PK
        string name
        string slug UK
        string industry
        string size_band
        string default_timezone
        string default_currency
        int retention_days
        boolean autopilot_enabled
        string email_sender_name
        string email_reply_to
        boolean custom_smtp_enabled
        string custom_smtp_host
        int custom_smtp_port
        string custom_smtp_username
        text custom_smtp_password_encrypted
        string custom_smtp_from_email
        boolean custom_smtp_use_tls
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    organization_members {
        uuid id PK
        uuid organization_id FK
        uuid user_id FK
        string role
        boolean is_active
        timestamp joined_at
    }

    invitations {
        uuid id PK
        uuid organization_id FK
        string email
        string role
        string token_hash UK
        uuid invited_by_id FK
        string status
        timestamp expires_at
        timestamp accepted_at
        timestamp created_at
    }

    jobs {
        uuid id PK
        uuid organization_id FK
        uuid created_by_id FK
        string title
        string department
        string location
        string work_mode
        string employment_type
        int experience_min_years
        int experience_max_years
        int salary_min
        int salary_max
        string currency
        text description
        text responsibilities
        text qualifications
        text application_instructions
        string status
        int revision
        timestamp published_at
        timestamp closing_date
        timestamp archived_at
        timestamp created_at
        timestamp updated_at
    }

    job_requirements {
        uuid id PK
        uuid organization_id FK
        uuid job_id FK
        string category
        string label
        text description
        string importance
        int weight
        int sort_order
        timestamp created_at
    }

    candidates {
        uuid id PK
        uuid organization_id FK
        string full_name
        string email
        string phone
        string location
        string current_title
        float total_experience_years
        string linkedin_url
        string portfolio_url
        text summary
        string source
        boolean consent_given
        timestamp consent_at
        string consent_version
        json ai_extracted_snapshot
        boolean manually_edited
        timestamp deleted_at
        timestamp created_at
        timestamp updated_at
    }

    applications {
        uuid id PK
        uuid organization_id FK
        uuid job_id FK
        uuid candidate_id FK
        string stage
        string source
        text cover_note
        text recruiter_notes
        string decision_reason
        uuid stage_updated_by_id FK
        timestamp stage_updated_at
        timestamp created_at
        timestamp updated_at
    }

    resume_files {
        uuid id PK
        uuid organization_id FK
        uuid candidate_id FK
        uuid uploaded_by_id FK
        string storage_key UK
        string original_filename
        string mime_type
        int file_size_bytes
        string sha256_hash
        text extracted_text
        string processing_status
        string processing_error
        json parser_metadata
        timestamp processed_at
        timestamp created_at
    }

    candidate_skills {
        uuid id PK
        uuid organization_id FK
        uuid candidate_id FK
        string skill_name
        string proficiency
        string source_origin
        text evidence_excerpt
        float confidence
    }

    candidate_experiences {
        uuid id PK
        uuid organization_id FK
        uuid candidate_id FK
        string company
        string title
        string start_date
        string end_date
        boolean is_current
        text description
        string source_origin
        text evidence_excerpt
    }

    candidate_education {
        uuid id PK
        uuid organization_id FK
        uuid candidate_id FK
        string institution
        string degree
        string field_of_study
        string graduation_year
        string source_origin
        text evidence_excerpt
    }

    matching_runs {
        uuid id PK
        uuid organization_id FK
        uuid application_id FK
        uuid job_id FK
        uuid candidate_id FK
        uuid ai_run_id FK
        string status
        float coverage_percent
        json criteria_snapshot
        text summary
        text uncertainty_notes
        string prompt_version
        timestamp created_at
    }

    matching_evidence {
        uuid id PK
        uuid organization_id FK
        uuid matching_run_id FK
        uuid job_requirement_id FK
        string importance
        string evidence_status
        text evidence_excerpt
        string source_reference
        float confidence
        text explanation
    }

    interviews {
        uuid id PK
        uuid organization_id FK
        uuid application_id FK
        uuid interviewer_id FK
        string round_name
        string interview_type
        timestamp scheduled_start
        int duration_minutes
        string timezone
        string meeting_location
        string status
        text invitation_draft
        timestamp created_at
        timestamp updated_at
    }

    interview_questions {
        uuid id PK
        uuid organization_id FK
        uuid interview_id FK
        string category
        string difficulty
        text question_text
        text expected_concepts
        text rubric_guidance
        string source_origin
        boolean is_approved
        int sort_order
    }

    interview_feedback {
        uuid id PK
        uuid organization_id FK
        uuid interview_id FK
        uuid reviewer_id FK
        json rubric_scores
        text strengths
        text concerns
        string recommendation
        text raw_notes
        text ai_summary
        timestamp submitted_at
    }

    communications {
        uuid id PK
        uuid organization_id FK
        uuid application_id FK
        uuid author_id FK
        string comm_type
        string recipient_email
        string subject
        text body_draft
        string status
        string source_origin
        uuid approved_by_id FK
        timestamp approved_at
        timestamp sent_at
        timestamp created_at
    }

    activity_logs {
        uuid id PK
        uuid organization_id FK
        uuid actor_user_id FK
        string entity_type
        uuid entity_id
        string action
        json metadata
        timestamp created_at
    }

    ai_runs {
        uuid id PK
        uuid organization_id FK
        uuid triggered_by_id FK
        string task_type
        string provider
        string model
        string prompt_version
        string status
        int latency_ms
        int input_tokens
        int output_tokens
        string error_summary
        timestamp created_at
    }

    onboarding_records {
        uuid id PK
        uuid organization_id FK
        uuid application_id FK UK
        date joining_date
        string status
        json checklist
        text offer_draft
        timestamp created_at
        timestamp updated_at
    }
```

## 2. Detailed Entity Notes & Constraints

### Phase 1 Foundation Tables (Implemented First)
1. **`users`** — Global user identity. `email` unique (stored lowercase/trimmed). `password_hash` Argon2/bcrypt only.
2. **`organizations`** — Tenant root. `slug` unique URL-safe identifier. `default_currency` defaults to `'INR'`, `default_timezone` defaults to `'Asia/Kolkata'`.
3. **`organization_members`** — Join table linking `users` and `organizations` with `role` check (`owner`, `admin`, `recruiter`, `interviewer`). Unique constraint `(organization_id, user_id)`.
4. **`invitations`** — Pending invites with hashed token (`token_hash` unique, never store raw invite tokens), `status` (`pending`, `accepted`, `revoked`, `expired`).
5. **`jobs`** — Tenant-owned job postings. `status` (`draft`, `published`, `paused`, `closed`, `archived`). `work_mode` (`onsite`, `hybrid`, `remote`). `employment_type` (`full_time`, `part_time`, `contract`, `internship`).
6. **`job_requirements`** — Structured requirements per job. `category` (`skill`, `experience`, `education`, `responsibility`, `certification`, `other`), `importance` (`required`, `preferred`), `weight` integer `1..10`.
7. **`candidates`** — Tenant-owned candidate records. Composite index `(organization_id, email)`. Keeps `ai_extracted_snapshot` separate from current edited fields so provenance is preserved. Supports soft-delete (`deleted_at`) plus hard-delete workflow for privacy requests.
8. **`applications`** — Connects one `candidate` to one `job` inside one `organization`. Unique `(job_id, candidate_id)`. `stage` enum: `applied`, `screening`, `shortlisted`, `interview`, `selected`, `rejected`, `withdrawn`.
9. **`activity_logs`** — Append-only audit log for sensitive events. **Must never store passwords, tokens, or raw resume contents in `metadata`.**
10. **`ai_runs`** — Audit record for every AI invocation across all modules.

### Phase 2–3 Tables (Schema Designed Now, Migrated Incrementally)
- `resume_files`, `candidate_skills`, `candidate_experiences`, `candidate_education` (Phase 2 — Resume Intelligence).
- `matching_runs`, `matching_evidence` (Phase 2 — Explainable Matching).
- `interviews`, `interview_questions`, `interview_feedback` (Phase 3–4 — Interviews).
- `communications` (Phase 4 — Communications).
- `onboarding_records` (Release 3 — Onboarding).

## 3. Indexes & Performance Strategy

Every tenant-owned table includes:
- Index on `organization_id`.
- Composite indexes matching common queries:
  - `jobs(organization_id, status, created_at DESC)`
  - `job_requirements(job_id, importance, sort_order)`
  - `candidates(organization_id, email)` and `candidates(organization_id, created_at DESC)`
  - `applications(organization_id, job_id, stage)` and `applications(organization_id, candidate_id)`
  - `activity_logs(organization_id, entity_type, entity_id, created_at DESC)`
  - `ai_runs(organization_id, task_type, created_at DESC)`

## 4. Tenant Isolation Rules

1. **Mandatory `organization_id` column** on every tenant-owned entity (even child tables like `job_requirements`, `matching_evidence`, `interview_feedback`) to prevent cross-tenant joins or accidental ID-guessing leaks.
2. **Application-layer enforcement:** Repository methods require `organization_id` as an explicit parameter.
3. **Database-layer integrity:** Foreign keys guarantee referential integrity; future PostgreSQL hardening can add Row-Level Security (RLS) policies on top of repository checks.
4. **No cross-tenant unique collisions:** Candidate emails are **not** globally unique; they are scoped per `organization_id` so two recruitment agencies can independently hold records for the same applicant without leaking existence.
5. **Privacy & deletion:** Hard-delete cascade paths remove `resume_files` (plus disk blob), parsed profile tables, and matching records when a candidate requests erasure under retention policy, while retaining minimized anonymized audit logs.

## 5. Responsible AI Data Guardrails in Schema

- No columns for `gender`, `age`, `date_of_birth`, `religion`, `caste`, `ethnicity`, `marital_status`, `disability`, `photo_url`, or `government_id`.
- `matching_evidence.evidence_status` explicitly includes `not_found` and `needs_verification` so missing resume details are never encoded as negative skill claims.
- `ai_extracted_snapshot` keeps original AI output immutable alongside recruiter-corrected profile columns (`manually_edited = true`).
