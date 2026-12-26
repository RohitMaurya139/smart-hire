from __future__ import annotations

from ai_engine.config import ProviderConfig
from ai_engine.providers.base import BaseLLMProvider
from ai_engine.providers.registry import build_provider, list_registered_providers

SUPPORTED_PROVIDERS = list_registered_providers()


def get_llm_provider(
    provider_name: str = "mock",
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    timeout_seconds: float = 30.0,
) -> BaseLLMProvider:
    """Resolve a single provider from the centralized registry.

    For workflows, prefer `LLMRouter` (in `ai_engine.router`) so per-task routing,
    bounded retries, explicit fallbacks, and `ai_runs` logging apply automatically.
    """
    cfg = ProviderConfig(
        name=(provider_name or "mock").strip().lower(),
        api_key=api_key or "",
        base_url=base_url or "",
        default_model=model or "",
    )
    return build_provider(cfg.name, cfg, timeout_seconds=timeout_seconds)
