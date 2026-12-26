from __future__ import annotations

from collections.abc import Callable

from ai_engine.config import ProviderConfig
from ai_engine.providers.base import AIConfigurationError, BaseLLMProvider
from ai_engine.providers.gemini import GeminiProvider
from ai_engine.providers.groq import GroqProvider
from ai_engine.providers.mock import MockLLMProvider
from ai_engine.providers.nvidia import NvidiaProvider
from ai_engine.providers.openai_compat import OpenAICompatibleProvider

ProviderBuilder = Callable[[ProviderConfig, float], BaseLLMProvider]

_REGISTRY: dict[str, ProviderBuilder] = {}


def register_provider(name: str, builder: ProviderBuilder) -> None:
    """Register a custom or future free-tier LLM provider adapter by name."""
    normalized = name.strip().lower()
    if not normalized:
        raise ValueError("Provider name cannot be empty.")
    _REGISTRY[normalized] = builder


def register_openai_compatible_provider(
    name: str,
    *,
    default_base_url: str,
    default_model: str,
    free_tier_summary: str = "",
    privacy_warning: str = "Verify provider data-use terms before sending real candidate data.",
) -> None:
    """One-line helper to plug in any new free OpenAI-compatible LLM provider."""

    def _builder(cfg: ProviderConfig, timeout_seconds: float) -> BaseLLMProvider:
        return OpenAICompatibleProvider(
            name=name.strip().lower(),
            api_key=cfg.api_key,
            base_url=cfg.base_url or default_base_url,
            default_model=cfg.default_model or default_model,
            timeout_seconds=timeout_seconds,
            free_tier_summary=cfg.free_tier_notes or free_tier_summary,
            privacy_warning=privacy_warning,
            commercial_use_allowed_free=cfg.commercial_use_allowed_free,
        )

    register_provider(name, _builder)


def list_registered_providers() -> tuple[str, ...]:
    return tuple(_REGISTRY.keys())


def build_provider(
    name: str,
    config: ProviderConfig,
    *,
    timeout_seconds: float = 30.0,
) -> BaseLLMProvider:
    normalized = (name or "").strip().lower()
    builder = _REGISTRY.get(normalized)
    if builder is None:
        supported = ", ".join(list_registered_providers())
        raise AIConfigurationError(
            f"Unsupported AI provider '{name}'. Registered providers: {supported}",
            provider=normalized or "unknown",
            model=config.default_model,
        )
    return builder(config, timeout_seconds)


def _register_builtin_providers() -> None:
    register_provider(
        "mock",
        lambda cfg, _timeout: MockLLMProvider(
            model=cfg.default_model or "mock-deterministic-v1",
        ),
    )
    register_provider(
        "gemini",
        lambda cfg, timeout: GeminiProvider(
            api_key=cfg.api_key,
            model=cfg.default_model or "gemini-3.8-flash",
            base_url=cfg.base_url or "https://generativelanguage.googleapis.com/v1beta",
            timeout_seconds=timeout,
        ),
    )
    register_provider(
        "groq",
        lambda cfg, timeout: GroqProvider(
            api_key=cfg.api_key,
            model=cfg.default_model or "openai/gpt-oss-20b",
            base_url=cfg.base_url or "https://api.groq.com/openai/v1",
            timeout_seconds=timeout,
        ),
    )
    register_provider(
        "nvidia",
        lambda cfg, timeout: NvidiaProvider(
            api_key=cfg.api_key,
            model=cfg.default_model or "nvidia/nemotron-3.5-lightning-30b-a3b",
            base_url=cfg.base_url or "https://integrate.api.nvidia.com/v1",
            timeout_seconds=timeout,
        ),
    )


_register_builtin_providers()
