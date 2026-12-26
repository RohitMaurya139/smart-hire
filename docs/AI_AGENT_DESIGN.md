# AI Agent & Provider Design — HireFlow AI

> **Core Principle:** Decision-support only — never autonomous hiring, rejecting, or hiding candidates.
> **Zero-Budget Requirement:** Provider-agnostic adapter supporting `mock` (default keyless mode) plus free-tier hosted APIs (Gemini, Groq, NVIDIA). No Ollama or large local LLMs.
> **Source of Truth:** [`../PROJECT_CONTEXT.md`](../PROJECT_CONTEXT.md)

---

## 1. Provider-Agnostic LLM Layer (`ai_engine/providers/`)

All AI calls flow through a single interface so no business logic hardcodes a model vendor:

```python
class BaseLLMProvider(Protocol):
    name: str
    default_model: str

    def generate_text(self, prompt: str, *, system: str | None = None, model: str | None = None, temperature: float = 0.2) -> LLMTextResult: ...
    def generate_structured(self, prompt: str, schema: type[T], *, system: str | None = None, model: str | None = None, temperature: float = 0.1) -> LLMStructuredResult[T]: ...
    def get_metadata(self) -> ProviderMetadata: ...
    def health_check(self) -> ProviderHealth: ...
```

### Supported Providers & Verified Model Catalog (Dec 2026)

| Provider Key | Official Base URL | Candidate Model IDs | Verified Free-Tier / Pricing Reality | Privacy / Usage Caveat |
|---|---|---|---|---|
| `mock` | Local (no network) | `mock-deterministic-v1` (default) | Unlimited (₹0) | Zero external data transmission |
| `gemini` | `https://generativelanguage.googleapis.com/v1beta` | **`gemini-3.8-flash`** (default), `gemini-helium` | `gemini-3.8-flash`: free tier available in AI Studio (paid: $0.75/$3.75 per 1M thru Dec 2026 → $1.50/$7.50 from Jan 2027). `gemini-helium`: lightweight testing on AI Studio; paid standard **$1.50/$7.50 per 1M**. | Free tier prompts/outputs may improve Google products — synthetic data only in dev |
| `groq` | `https://api.groq.com/openai/v1` | **`openai/gpt-oss-20b`** (default), `openai/gpt-oss-120b` | Free tier exists (org-level dynamic limits: ~10–30 RPM, ~8K TPM, ~200K TPD typical baseline — verify in Groq Console). | Check retention terms & live model availability in Groq Console |
| `nvidia` | `https://integrate.api.nvidia.com/v1` | **`nvidia/nemotron-3.5-lightning-30b-a3b`** (default), `deepseek-ai/deepseek-v4-flash` *(note: check `/models` for `v4.1-flash`)*, `meta/llama-3.3-70b-instruct` | Free dev/prototyping tier (dynamic RPM ~40 baseline; no auto-billing). | **Non-commercial dev/prototyping only** — do not send real candidate PII |

> **Important:** Appearing in a provider catalog does **not** guarantee a model is free or enabled for a specific account. Verify live eligibility inside each provider console before configuring production traffic.

### Dynamic Model Discovery (`ai_engine/discovery.py`)

- Each adapter implements `list_models()` (`GET {base_url}/models` — zero inference tokens, header auth).
- `ModelDiscoveryService` caches results in a thread-safe TTL cache (`AI_MODEL_DISCOVERY_CACHE_TTL_SECONDS=3600`), records UTC `retrieved_at`, never calls `/models` on every inference request, and handles unconfigured/network/HTTP errors gracefully.
- **No silent model substitution:** If a configured model ID is missing or returns HTTP `404` / `model_not_found`, `AIInvalidModelError` (`fallback_eligible=False`) is raised explicitly.
- API endpoint: `GET /api/v1/ai/providers/{provider_name}/models?refresh=false`.

### Per-Task Model Routing (Precedence)

1. Explicit env vars: `AI_RESUME_EXTRACTION_{PROVIDER,MODEL}`, `AI_JOB_ANALYSIS_{PROVIDER,MODEL}`, `AI_MATCHING_{PROVIDER,MODEL}`, `AI_INTERVIEW_{PROVIDER,MODEL}`, `AI_COMMUNICATION_{PROVIDER,MODEL}`, `AI_ASSISTANT_{PROVIDER,MODEL}`, `AI_ANALYTICS_{PROVIDER,MODEL}`.
2. Optional `AI_TASK_ROUTES_JSON`.
3. Default `AI_PROVIDER` (`mock`) + provider default model.

### Model Update Procedure

1. Query `GET /api/v1/ai/providers/{provider}/models?refresh=true` with backend credentials configured.
2. Verify current pricing, free-tier quotas, and data-use policy in the provider dashboard.
3. Update `.env` (never commit `.env`), re-run `pytest backend -v`, and record model changes in `docs/DECISIONS.md` and `docs/CHANGELOG.md`.

### Embedding Providers (`ai_engine/embeddings.py`)

| Provider | Model ID | Live Account Status | Notes |
|---|---|---|---|
| `mock` | `mock-embed-v1` (default) | Unlimited local (₹0) | Deterministic 32-dim unit vector for tests & keyless dev |
| `gemini` | `gemini-embedding-001` | **Verified `available=True`** (found among 75 paginated models) | Uses `x-goog-api-key` header + `RETRIEVAL_QUERY`/`RETRIEVAL_DOCUMENT`; watch free-tier data policy |
| `nvidia` | `nvidia/nemotron-3.5-embed-8b` | **Verified `available=True`** | OpenAI-compatible `/embeddings` with `input_type`; **non-commercial dev only** |

Configured via `AI_EMBEDDING_PROVIDER` (default `mock`), `GEMINI_EMBEDDING_MODEL`, and `NVIDIA_EMBEDDING_MODEL`. Status endpoint: `GET /api/v1/ai/embeddings`.

> **Extensibility:** Any future free OpenAI-compatible provider (OpenRouter, Cerebras, etc.) can be registered in one line using `register_openai_compatible_provider()` in `ai_engine/providers/registry.py`, or a custom adapter via `register_provider()`.

### Centralized `LLMRouter` (`ai_engine/router.py`) & Backend Wiring (`backend/app/services/ai_service.py`)

All LangChain and LangGraph workflows MUST obtain LLM execution through `create_ai_router()` / `LLMRouter` — never by directly instantiating vendor SDKs inside route handlers, services, or workflow nodes.

- **Per-Task Routing:** Configure `AI_TASK_ROUTES_JSON` to map named `AITask` entries (`resume_extraction`, `job_analysis`, `matching_explanation`, `interview_preparation`, `communication_draft`, `analytics_report`, `recruiter_assistant`) to different providers/models.
- **Typed Error Classification:** `AIConfigurationError`, `AIRateLimitError` (parses `Retry-After`), `AIQuotaExhaustedError` (skips retries → immediate fallback), `AIProviderUnavailableError` (timeout/5xx/network), `AIInvalidOutputError` (invalid JSON or Pydantic mismatch).
- **Explicit Fallbacks Only:** `AI_FALLBACK_PROVIDERS` (comma-separated, e.g. `groq,nvidia`). Empty = fail explicitly; never silently switch to paid providers or hide outages.
- **Sanitized Audit Logging:** `execution_logger` persists every attempt outcome to `ai_runs` (`task_type`, `provider`, `model`, `prompt_version`, `status`, `latency_ms`, `input_tokens`, `output_tokens`, `error_summary` with `fallback_from`/`attempts`). API keys, prompts, and resume PII are never logged.
- **Observability Endpoints:**
  - `GET /api/v1/ai/providers` — provider readiness, free-tier summaries, privacy warnings, and task routing map (keys never returned).
  - `GET /api/v1/ai/runs` — paginated, tenant-scoped `ai_runs` history.

---

## 2. Responsible AI Guardrails (Enforced Across All Agents)

1. **No Autonomous Decisions:** AI cannot move applications to `shortlisted`, `selected`, or `rejected`.
2. **Protected Traits Excluded:** Prompts and schemas explicitly forbid extracting, inferring, or scoring on age, gender, religion, caste, ethnicity, disability, marital status, photographs, voice, or proxies.
3. **Unknown != Absent:** Missing resume details must be labeled `"not_found"` or `"unknown"`, never treated as proof a candidate lacks the skill.
4. **Provenance Mandatory:** Extracted fields and matching claims cite source text excerpts or section references.
5. **Strict Output Validation:** Every LLM output is validated against a Pydantic v2 schema. Invalid JSON or schema mismatch triggers bounded repair/error surfacing — never unvalidated persistence.
6. **Human Review Flag:** Low-confidence fields or ambiguous evidence set `needs_review` / `needs_verification`.

---

## 3. Agent & LangGraph Workflow Catalog

Only multi-step, stateful workflows use LangGraph. Deterministic CRUD and metric calculations stay in plain Python services.

### 1. Resume Processing Agent (Phase 2)
- **Purpose:** Convert extracted PDF/DOCX text into a verified, structured candidate profile.
- **Input:** Cleaned resume text (with page markers), `organization_id`, `resume_file_id`.
- **Output:** `ParsedResumeProfile` (contact info when present, location optional, education[], experience[], skills[], projects[], certifications[], `total_experience_years: float | None`, per-field provenance excerpts, `uncertain_fields[]`).
- **Responsibilities:** Clean text → extract structured fields → validate schema → compute conservative total experience (or `None`) → flag low-confidence items for human review.
- **Tools:** Local text cleaner, Pydantic validator, immutable `ai_extracted_snapshot` writer (via service).
- **Prompt Design:** System prompt enforces "extract only explicitly stated facts; return `null` when absent; ignore protected traits; include verbatim source excerpt".
- **State Management:** LangGraph state tracks `raw_text`, `parsed_draft`, `validation_errors`, `retry_count`, `final_profile`, `status`.
- **Validation:** Email/URL format normalization, date sanity checks, non-hallucination excerpt check.
- **Error Handling:** Malformed LLM JSON → 1 bounded retry → mark `needs_review` or `failed` with sanitized error summary.
- **Human Approval:** Recruiter reviews and may edit any field before locking; `manually_edited` preserved.

### 2. Job Requirement Analysis Agent (Phase 2)
- **Purpose:** Help recruiters draft/refine JDs and extract structured `required` vs `preferred` job requirements.
- **Input:** Draft title, department, rough notes/text, experience band, work mode.
- **Output:** `AnalyzedJobDraft` (refined description, responsibilities, qualifications, structured `requirements[]` with category, importance `required`/`preferred`, suggested weight `1..10`, inclusive-language check notes).
- **Responsibilities:** Structure free text into auditable requirements and highlight vague/biased phrasing (e.g., age limits, gendered wording).
- **Tools:** Schema validator (read-only suggestion generator).
- **Prompt Design:** Avoid exclusionary or protected-trait criteria; prefer observable skills/outcomes.
- **Validation:** Weights clamped `1..10`, enum validation for `category` and `importance`.
- **Error Handling:** Returns partial warning if LLM unavailable; recruiter can always write requirements manually.
- **Human Approval:** **Mandatory** — drafts are never auto-published.

### 3. Candidate Matching Agent (Phase 2)
- **Purpose:** Produce an explainable, requirement-by-requirement evidence report comparing one candidate profile to one job.
- **Input:** Job's structured `job_requirements[]` + Candidate's structured profile & resume excerpts (same tenant).
- **Output:** `MatchingReport` (`criteria_results[]` each with `requirement_id`, `evidence_status` in `{evidence_found, not_found, needs_verification}`, `evidence_excerpt`, `source_reference`, `explanation`, `confidence`; transparent `coverage_percent` calculated deterministically in Python from recruiter weights; `uncertainty_notes`).
- **Responsibilities:** Evaluate each requirement individually against documented evidence; Python service calculates weighted coverage formula deterministically (never trusting LLM math).
- **Tools:** Scoped read-only loaders for job requirements & candidate profile.
- **Prompt Design:** Cite exact resume text; never invent qualifications; never speculate on job performance, culture fit, or personality.
- **State Management:** LangGraph iterates requirements → validates evidence citations → deterministic Python coverage aggregation → persist `matching_runs` + `matching_evidence`.
- **Error Handling:** Partial requirement evaluation failure marks that criterion `needs_verification`.
- **Human Approval:** Displayed strictly as decision-support; zero automatic stage transitions.

### 4. Interview Preparation Agent (Phase 3)
- **Purpose:** Generate role-specific interview questions, evaluation rubrics, expected answer concepts, and follow-ups.
- **Input:** Approved job requirements, interview round type, difficulty level, optional candidate evidence gaps (`not_found` / `needs_verification`).
- **Output:** `InterviewPrepPack` (`questions[]` with `category` in `{technical, behavioral, hr}`, `difficulty`, `question_text`, `expected_concepts`, `rubric_guidance`, `follow_ups[]`).
- **Responsibilities:** Align questions to job-relevant criteria; avoid illegal/protected-trait interview questions.
- **Tools:** Read-only job & evidence-gap fetcher.
- **Validation:** Category/difficulty enums, non-empty rubric guidance.
- **Error Handling:** Fallback prompt retry; recruiter can add/edit/delete any question manually.
- **Human Approval:** Questions saved as drafts (`is_approved=false`) until approved by recruiter/interviewer.

### 5. Communication Drafting Agent (Phase 4)
- **Purpose:** Draft application confirmations, interview invitations, reminders, follow-ups, and status updates.
- **Input:** Communication type, job title, candidate first name/name, scheduled interview details (with timezone), recruiter tone preference.
- **Output:** `CommunicationDraft` (`subject`, `body_draft`, `placeholders_to_verify[]`).
- **Responsibilities:** Produce respectful, accurate, jargon-free drafts with clear timezone/date info.
- **Tools:** Read-only application & interview summary fetcher.
- **Validation:** Verify required date/timezone placeholders are flagged if missing.
- **Error Handling:** Template fallback when live LLM is unavailable.
- **Human Approval:** **Mandatory** — never auto-sends emails; human edits, approves, copies, or dispatches via configured sandbox/provider.

### 6. Recruitment Analytics Agent (Phase 3/5)
- **Purpose:** Summarize authorized, pre-aggregated organization metrics into concise narrative reports.
- **Input:** Pre-computed JSON analytics payload from `analytics_service` (no raw SQL, no candidate PII).
- **Output:** `AnalyticsReport` (`executive_summary`, `key_observations[]`, `bottlenecks[]`, `suggested_followups[]`, `data_caveats[]`).
- **Responsibilities:** Interpret verified metrics accurately without inventing numbers.
- **Tools:** Read-only aggregated analytics service methods (**never** execute model-generated SQL).
- **Validation:** Reject/flag numbers not grounded in input payload where feasible.
- **Human Approval:** Displayed clearly as an AI-generated summary alongside authoritative charts/tables.

### 7. AI Recruiter Assistant (Phase 3)
- **Purpose:** Conversational workspace assistant for authorized recruitment queries and safe draft actions.
- **Input:** User prompt, authenticated `CurrentContext(user_id, org_id, role)`.
- **Output:** Structured response (`message`, `tool_calls_used[]`, `citations[]`, optional `pending_confirmation` action proposal).
- **Responsibilities:** Answer questions like "Show candidates awaiting interviews" or "Summarize applications for Backend Engineer" using explicit, tenant-scoped tools.
- **Tools (Allowlisted Only):**
  - *Read-only first:* `list_jobs`, `get_job_summary`, `list_applications_by_stage`, `get_candidate_summary`, `get_analytics_overview`.
  - *Write proposals (confirmation required):* `propose_stage_change`, `propose_communication_draft`, `propose_interview_questions`.
- **Validation:** Strict Pydantic tool-argument schemas; backend RBAC check inside every tool.
- **Human Approval:** **Mandatory two-step confirmation** for any write action.

### 8. Supervisor / Workflow Orchestrator (Phase 3)
- **Purpose:** Route complex multi-step user intents in LangGraph to the appropriate specialized workflow or safe read-only tool.
- **Input:** Authenticated intent + workspace context.
- **Output:** Routed workflow execution or clarification request.
- **Constraints:** No direct DB handle; cannot bypass tool allowlists, role checks, or human-approval gates.
- **Error Handling:** Graceful fallback to deterministic menu/error message on ambiguity or provider outage.

---

## 4. Testing Strategy for AI Layer

- All automated tests run with `AI_PROVIDER=mock` or injected stub providers — **zero** paid/network calls in CI.
- Test strict Pydantic parsing, malformed JSON rejection, missing-evidence handling (`not_found`), protected-trait exclusion, provider fallback behavior, and cross-tenant tool denial.
