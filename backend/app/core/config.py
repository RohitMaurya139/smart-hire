from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(REPO_ROOT / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: str = "development"
    app_name: str = "SmartHire"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    jwt_secret_key: str = "dev-only-change-me-to-a-long-random-secret-key-min-32-chars"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440

    # Baseline in-memory rate limiting (per IP per minute; zero Redis cost)
    rate_limit_enabled: bool = True
    rate_limit_auth_per_minute: int = 30
    rate_limit_public_apply_per_minute: int = 20

    cors_origins: str = "http://localhost:3000"

    # Defaults to local SQLite ONLY when no DATABASE_URL env var is supplied,
    # so fresh clones stay runnable even before Docker PostgreSQL is booted.
    # Set DATABASE_URL=postgresql+psycopg://... in .env for PostgreSQL.
    database_url: str = f"sqlite:///{(REPO_ROOT / 'backend' / 'hireflow_dev.db').as_posix()}"

    storage_backend: str = "local"
    local_storage_path: str = str(REPO_ROOT / "backend" / "storage")
    max_upload_size_mb: int = 5

    # --- Centralized Multi-LLM Configuration (backend-only; NEVER expose keys to frontend) ---
    ai_provider: str = "mock"
    ai_default_model: str = ""
    # Comma-separated explicit fallback chain (e.g. "groq,nvidia"). Empty = no automatic fallback.
    ai_fallback_providers: str = ""
    ai_request_timeout_seconds: float = 30.0
    ai_max_retries_per_provider: int = 2
    ai_retry_backoff_seconds: float = 0.5
    ai_max_retry_wait_seconds: float = 8.0
    ai_model_discovery_cache_ttl_seconds: int = 3600

    # Optional per-task JSON routing map (overridden by explicit per-task env vars below)
    ai_task_routes_json: str = ""

    # Explicit per-task provider/model overrides (leave blank to inherit AI_PROVIDER/default model)
    ai_resume_extraction_provider: str = ""
    ai_resume_extraction_model: str = ""
    ai_job_analysis_provider: str = ""
    ai_job_analysis_model: str = ""
    ai_matching_provider: str = ""
    ai_matching_model: str = ""
    ai_interview_provider: str = ""
    ai_interview_model: str = ""
    ai_communication_provider: str = ""
    ai_communication_model: str = ""
    ai_assistant_provider: str = ""
    ai_assistant_model: str = ""
    ai_analytics_provider: str = ""
    ai_analytics_model: str = ""

    # Google Gemini (Google AI Studio — verify free-tier quota per model; gemini-helium is paid std)
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta"

    # Groq (OpenAI-compatible free tier — check live limits in Groq Console)
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    groq_base_url: str = "https://api.groq.com/openai/v1"

    # NVIDIA NIM (build.nvidia.com OpenAI-compatible free tier — non-commercial dev/prototyping)
    nvidia_api_key: str = ""
    nvidia_model: str = "nvidia/nemotron-3.5-lightning-30b-a3b"
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"

    # Centralized Embedding Configuration (default mock = ₹0, zero external calls)
    ai_embedding_provider: str = "mock"
    gemini_embedding_model: str = "gemini-embedding-001"
    nvidia_embedding_model: str = "nvidia/nemotron-3.5-embed-8b"

    # --- Google OAuth 2.0 (backend-only; NEVER expose GOOGLE_CLIENT_SECRET to frontend) ---
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"
    frontend_url: str = "http://localhost:3000"

    # --- Email Delivery (backend-only; default 'sandbox' = zero external emails sent) ---
    email_backend: str = "sandbox"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_from_name: str = "SmartHire"
    smtp_use_tls: bool = True
    # Dedicated Fernet key for encrypting per-workspace custom SMTP passwords at rest.
    # Leave blank in local dev to derive deterministically from JWT_SECRET_KEY.
    smtp_encryption_key: str = ""

    @property
    def smtp_configured(self) -> bool:
        return bool(
            self.smtp_host.strip()
            and self.smtp_username.strip()
            and self.smtp_password.strip()
            and (self.smtp_from_email.strip() or self.smtp_username.strip())
        )

    @property
    def google_oauth_enabled(self) -> bool:
        return bool(self.google_client_id.strip() and self.google_client_secret.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def ai_fallback_provider_list(self) -> tuple[str, ...]:
        return tuple(p.strip().lower() for p in self.ai_fallback_providers.split(",") if p.strip())

    @property
    def parsed_ai_task_routes(self) -> dict[str, dict[str, object]]:
        if not self.ai_task_routes_json.strip():
            return {}
        try:
            data = json.loads(self.ai_task_routes_json)
            return data if isinstance(data, dict) else {}
        except ValueError:
            return {}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
