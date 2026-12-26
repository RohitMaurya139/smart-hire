from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class AITask(StrEnum):
    """Named recruitment AI tasks eligible for per-task provider/model routing."""

    GENERAL = "general"
    RESUME_EXTRACTION = "resume_extraction"
    JOB_ANALYSIS = "job_analysis"
    MATCHING_EXPLANATION = "matching_explanation"
    INTERVIEW_PREPARATION = "interview_preparation"
    COMMUNICATION_DRAFT = "communication_draft"
    ANALYTICS_REPORT = "analytics_report"
    RECRUITER_ASSISTANT = "recruiter_assistant"


@dataclass(frozen=True)
class ProviderConfig:
    """Backend-only configuration for one LLM provider."""

    name: str
    api_key: str = ""
    base_url: str = ""
    default_model: str = ""
    enabled: bool = True
    free_tier_notes: str = ""
    commercial_use_allowed_free: bool = False


@dataclass(frozen=True)
class TaskRoute:
    """Optional override routing a specific AI task to a dedicated provider/model."""

    provider: str
    model: str | None = None
    temperature: float | None = None


@dataclass(frozen=True)
class AIRouterConfig:
    """Centralized configuration for multi-provider routing, retries, and fallbacks."""

    default_provider: str = "mock"
    default_model: str = ""
    fallback_providers: tuple[str, ...] = ()
    request_timeout_seconds: float = 30.0
    max_retries_per_provider: int = 2
    retry_backoff_seconds: float = 0.5
    max_retry_wait_seconds: float = 8.0
    task_routes: dict[str, TaskRoute] = field(default_factory=dict)
    providers: dict[str, ProviderConfig] = field(default_factory=dict)

    def get_provider_config(self, provider_name: str) -> ProviderConfig:
        normalized = provider_name.strip().lower()
        return self.providers.get(normalized, ProviderConfig(name=normalized))
