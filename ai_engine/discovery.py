from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from ai_engine.providers.base import AIConfigurationError, AIProviderError, BaseLLMProvider


@dataclass(frozen=True)
class ModelDiscoveryResult:
    provider: str
    models: list[str]
    status: str  # ok | unconfigured | error
    retrieved_at: str
    cached: bool
    configured_model: str
    configured_model_available: bool | None
    error_summary: str | None = None


@dataclass
class _CacheEntry:
    models: list[str]
    retrieved_at: str
    expires_at: float


class ModelDiscoveryService:
    """Thread-safe TTL-cached dynamic model discovery for configured LLM providers.

    Rules:
    - Never called on every inference request (cached for `cache_ttl_seconds`).
    - Records UTC retrieval timestamp for every refresh.
    - Handles unconfigured/network/HTTP errors gracefully (never crashes callers).
    - Validates configured model IDs WITHOUT silently substituting another model.
    """

    def __init__(
        self,
        *,
        cache_ttl_seconds: int = 3600,
        clock_fn: Callable[[], float] = time.monotonic,
    ) -> None:
        self.cache_ttl_seconds = max(1, cache_ttl_seconds)
        self._clock = clock_fn
        self._lock = threading.Lock()
        self._cache: dict[str, _CacheEntry] = {}

    def clear_cache(self, provider: str | None = None) -> None:
        with self._lock:
            if provider is None:
                self._cache.clear()
            else:
                self._cache.pop(provider.strip().lower(), None)

    def discover(
        self,
        provider: BaseLLMProvider,
        *,
        configured_model: str | None = None,
        force_refresh: bool = False,
    ) -> ModelDiscoveryResult:
        name = provider.name.strip().lower()
        target_model = (configured_model or provider.default_model).strip()
        now_mono = self._clock()

        if not force_refresh:
            with self._lock:
                entry = self._cache.get(name)
                if entry is not None and now_mono < entry.expires_at:
                    return ModelDiscoveryResult(
                        provider=name,
                        models=list(entry.models),
                        status="ok",
                        retrieved_at=entry.retrieved_at,
                        cached=True,
                        configured_model=target_model,
                        configured_model_available=(
                            target_model in entry.models if target_model else None
                        ),
                    )

        retrieved_at = datetime.now(UTC).isoformat()
        try:
            models = list(provider.list_models())
        except AIConfigurationError as exc:
            return ModelDiscoveryResult(
                provider=name,
                models=[],
                status="unconfigured",
                retrieved_at=retrieved_at,
                cached=False,
                configured_model=target_model,
                configured_model_available=None,
                error_summary=str(exc)[:300],
            )
        except AIProviderError as exc:
            return ModelDiscoveryResult(
                provider=name,
                models=[],
                status="error",
                retrieved_at=retrieved_at,
                cached=False,
                configured_model=target_model,
                configured_model_available=None,
                error_summary=str(exc)[:300],
            )

        with self._lock:
            self._cache[name] = _CacheEntry(
                models=list(models),
                retrieved_at=retrieved_at,
                expires_at=now_mono + self.cache_ttl_seconds,
            )

        return ModelDiscoveryResult(
            provider=name,
            models=models,
            status="ok",
            retrieved_at=retrieved_at,
            cached=False,
            configured_model=target_model,
            configured_model_available=(target_model in models if target_model else None),
        )
