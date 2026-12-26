from __future__ import annotations

import time
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from ai_engine.providers.base import (
    AIInvalidOutputError,
    LLMStructuredResult,
    LLMTextResult,
    ProviderHealth,
    ProviderMetadata,
)

T = TypeVar("T", bound=BaseModel)


class MockLLMProvider:
    """Deterministic zero-cost LLM provider for local dev, demos, and automated tests.

    Never makes network requests and never requires an API key.
    """

    def __init__(
        self,
        model: str = "mock-deterministic-v1",
        *,
        structured_fixtures: dict[str, dict[str, object]] | None = None,
    ) -> None:
        self.name = "mock"
        self.default_model = model or "mock-deterministic-v1"
        self._structured_fixtures = structured_fixtures or {}

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
    ) -> LLMTextResult:
        started = time.perf_counter()
        active_model = model or self.default_model
        preview = prompt.strip().splitlines()[0][:120] if prompt.strip() else "empty prompt"
        text = (
            "[MOCK AI RESPONSE — configure GEMINI_API_KEY, GROQ_API_KEY, or NVIDIA_API_KEY "
            f"for live output] Received request: {preview}"
        )
        latency_ms = int((time.perf_counter() - started) * 1000)
        return LLMTextResult(
            text=text,
            provider=self.name,
            model=active_model,
            latency_ms=latency_ms,
            input_tokens=max(1, len(prompt.split())),
            output_tokens=max(1, len(text.split())),
        )

    def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.1,
    ) -> LLMStructuredResult[T]:
        started = time.perf_counter()
        active_model = model or self.default_model
        payload = self._structured_fixtures.get(schema.__name__, {})
        try:
            instance = schema.model_validate(payload)
        except ValidationError as exc:
            raise AIInvalidOutputError(
                f"Mock fixture failed Pydantic validation for {schema.__name__}.",
                provider=self.name,
                model=active_model,
            ) from exc
        latency_ms = int((time.perf_counter() - started) * 1000)
        return LLMStructuredResult(
            data=instance,
            provider=self.name,
            model=active_model,
            latency_ms=latency_ms,
            input_tokens=max(1, len(prompt.split())),
            output_tokens=1,
        )

    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider=self.name,
            default_model=self.default_model,
            supports_structured_output=True,
            structured_output_mode="pydantic_fixture",
            is_mock=True,
            free_tier_summary="Unlimited local mock (₹0, zero network access).",
            privacy_warning="No external data transmission.",
            commercial_use_allowed_free=True,
        )

    def health_check(self) -> ProviderHealth:
        return ProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=True,
            configured=True,
            is_mock=True,
            detail="Mock provider ready (no external API key required).",
            free_tier_summary="Unlimited local mock (₹0, zero network access).",
            privacy_warning="No external data transmission.",
        )

    def list_models(self) -> list[str]:
        return [self.default_model, "mock-deterministic-v1"]
