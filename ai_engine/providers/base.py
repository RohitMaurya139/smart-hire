from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class AIProviderError(RuntimeError):
    """Base error for all centralized AI provider failures."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
        status_code: int | None = None,
        retryable: bool = False,
        fallback_eligible: bool = True,
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.model = model
        self.status_code = status_code
        self.retryable = retryable
        self.fallback_eligible = fallback_eligible


class AIConfigurationError(AIProviderError):
    """Missing API key, unknown provider, or invalid model configuration."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
    ) -> None:
        super().__init__(
            message,
            provider=provider,
            model=model,
            retryable=False,
            fallback_eligible=True,
        )


class AIInvalidModelError(AIConfigurationError):
    """Configured model ID is invalid or unavailable for the account.

    Never automatically substitutes a different model.
    """

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
    ) -> None:
        super().__init__(message, provider=provider, model=model)
        self.fallback_eligible = False


class AIRateLimitError(AIProviderError):
    """Transient HTTP 429 rate limit; retryable within budget and fallback-eligible."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
        retry_after_seconds: float | None = None,
    ) -> None:
        super().__init__(
            message,
            provider=provider,
            model=model,
            status_code=429,
            retryable=True,
            fallback_eligible=True,
        )
        self.retry_after_seconds = retry_after_seconds


class AIQuotaExhaustedError(AIProviderError):
    """Daily/monthly free quota exhausted; skip retries and move to explicit fallback."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
        status_code: int | None = 429,
    ) -> None:
        super().__init__(
            message,
            provider=provider,
            model=model,
            status_code=status_code,
            retryable=False,
            fallback_eligible=True,
        )


class AIProviderUnavailableError(AIProviderError):
    """Timeout, DNS/connection error, or upstream 5xx outage."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
        status_code: int | None = None,
    ) -> None:
        super().__init__(
            message,
            provider=provider,
            model=model,
            status_code=status_code,
            retryable=True,
            fallback_eligible=True,
        )


class AIInvalidOutputError(AIProviderError):
    """Model returned non-JSON or payload failing Pydantic schema validation."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "unknown",
        model: str = "",
    ) -> None:
        super().__init__(
            message,
            provider=provider,
            model=model,
            retryable=False,
            fallback_eligible=True,
        )


@dataclass(frozen=True)
class ProviderMetadata:
    provider: str
    default_model: str
    supports_structured_output: bool
    structured_output_mode: str = "json_schema"
    is_mock: bool = False
    base_url: str = ""
    free_tier_summary: str = ""
    privacy_warning: str = ""
    commercial_use_allowed_free: bool = False


@dataclass(frozen=True)
class ProviderHealth:
    provider: str
    model: str
    available: bool
    configured: bool
    is_mock: bool
    detail: str
    free_tier_summary: str = ""
    privacy_warning: str = ""


@dataclass(frozen=True)
class AIExecutionRecord:
    """Sanitized execution metadata safe to persist in `ai_runs` and structured logs.

    NEVER include prompts, raw resume text, candidate PII, or API keys.
    """

    task_type: str
    provider: str
    model: str
    prompt_version: str
    status: str  # completed | failed
    latency_ms: int
    attempts: int
    fallback_used: bool = False
    fallback_from: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    error_summary: str | None = None


@dataclass(frozen=True)
class LLMTextResult:
    text: str
    provider: str
    model: str
    latency_ms: int = 0
    input_tokens: int | None = None
    output_tokens: int | None = None
    attempts: int = 1
    fallback_used: bool = False
    fallback_from: str | None = None
    raw_metadata: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class LLMStructuredResult(Generic[T]):
    data: T
    provider: str
    model: str
    latency_ms: int = 0
    input_tokens: int | None = None
    output_tokens: int | None = None
    attempts: int = 1
    fallback_used: bool = False
    fallback_from: str | None = None
    raw_metadata: dict[str, object] = field(default_factory=dict)


class BaseLLMProvider(Protocol):
    name: str
    default_model: str

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
    ) -> LLMTextResult: ...

    def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.1,
    ) -> LLMStructuredResult[T]: ...

    def get_metadata(self) -> ProviderMetadata: ...

    def health_check(self) -> ProviderHealth: ...

    def list_models(self) -> list[str]: ...
