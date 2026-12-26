from __future__ import annotations

import logging
import time
from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel

from ai_engine.config import AIRouterConfig, AITask
from ai_engine.providers.base import (
    AIConfigurationError,
    AIExecutionRecord,
    AIProviderError,
    AIRateLimitError,
    BaseLLMProvider,
    LLMStructuredResult,
    LLMTextResult,
    ProviderHealth,
)
from ai_engine.providers.registry import build_provider, list_registered_providers

logger = logging.getLogger("hireflow.ai_engine.router")

T = TypeVar("T", bound=BaseModel)
ExecutionLogger = Callable[[AIExecutionRecord], None]
SleepFn = Callable[[float], None]


class LLMRouter:
    """Centralized, provider-agnostic router for all LangChain & LangGraph AI calls.

    Guarantees:
    - Zero hardcoded provider logic inside business services or workflows.
    - Per-task provider/model routing via `AIRouterConfig.task_routes`.
    - Bounded retries with backoff on transient rate limits (429) and outages (5xx/timeout).
    - Immediate skip-to-fallback on daily quota exhaustion or missing credentials.
    - Fallback ONLY executes providers explicitly configured in `fallback_providers`.
    - Logs sanitized `AIExecutionRecord` metadata (never prompts, PII, or API keys).
    """

    def __init__(
        self,
        config: AIRouterConfig,
        *,
        providers_override: dict[str, BaseLLMProvider] | None = None,
        execution_logger: ExecutionLogger | None = None,
        sleep_fn: SleepFn = time.sleep,
    ) -> None:
        self.config = config
        self._providers_override = providers_override or {}
        self._execution_logger = execution_logger
        self._sleep = sleep_fn

    def resolve_chain(self, task: AITask | str = AITask.GENERAL) -> list[tuple[str, str | None]]:
        """Return ordered `[(provider_name, model_override), ...]` for a task."""
        task_key = task.value if isinstance(task, AITask) else str(task).strip().lower()
        route = self.config.task_routes.get(task_key)

        if route is not None:
            primary_provider = route.provider.strip().lower()
            primary_model = route.model
        else:
            primary_provider = self.config.default_provider.strip().lower()
            primary_model = self.config.default_model or None

        chain: list[tuple[str, str | None]] = [(primary_provider, primary_model)]
        seen: set[str] = {primary_provider}
        for fb in self.config.fallback_providers:
            fb_name = fb.strip().lower()
            if fb_name and fb_name not in seen:
                seen.add(fb_name)
                chain.append((fb_name, None))
        return chain

    def _get_provider(self, provider_name: str) -> BaseLLMProvider:
        normalized = provider_name.strip().lower()
        if normalized in self._providers_override:
            return self._providers_override[normalized]
        prov_cfg = self.config.get_provider_config(normalized)
        return build_provider(
            normalized,
            prov_cfg,
            timeout_seconds=self.config.request_timeout_seconds,
        )

    def _emit_log(self, record: AIExecutionRecord) -> None:
        logger.info(
            "ai_run task=%s provider=%s model=%s status=%s latency_ms=%d "
            "attempts=%d fallback_used=%s fallback_from=%s",
            record.task_type,
            record.provider,
            record.model,
            record.status,
            record.latency_ms,
            record.attempts,
            record.fallback_used,
            record.fallback_from or "",
        )
        if self._execution_logger is not None:
            try:
                self._execution_logger(record)
            except Exception:
                # Never break AI result delivery because of telemetry hook failure
                logger.warning("ai_run execution_logger hook raised an exception.")

    def _execute_with_retry_and_fallback(
        self,
        *,
        task: AITask | str,
        prompt_version: str,
        invoker: Callable[[BaseLLMProvider, str | None], LLMTextResult | LLMStructuredResult[Any]],
    ) -> tuple[LLMTextResult | LLMStructuredResult[Any], int, bool, str | None]:
        task_key = task.value if isinstance(task, AITask) else str(task)
        chain = self.resolve_chain(task_key)
        primary_name = chain[0][0]
        total_attempts = 0
        last_error: AIProviderError | None = None
        started_all = time.perf_counter()

        for provider_name, model_override in chain:
            is_fallback = provider_name != primary_name
            try:
                provider = self._get_provider(provider_name)
            except AIConfigurationError as exc:
                last_error = exc
                continue

            max_tries = max(1, self.config.max_retries_per_provider + 1)
            for attempt_idx in range(max_tries):
                total_attempts += 1
                try:
                    result = invoker(provider, model_override)
                    self._emit_log(
                        AIExecutionRecord(
                            task_type=task_key,
                            provider=result.provider,
                            model=result.model,
                            prompt_version=prompt_version,
                            status="completed",
                            latency_ms=result.latency_ms,
                            attempts=total_attempts,
                            fallback_used=is_fallback,
                            fallback_from=primary_name if is_fallback else None,
                            input_tokens=result.input_tokens,
                            output_tokens=result.output_tokens,
                        )
                    )
                    return (
                        result,
                        total_attempts,
                        is_fallback,
                        primary_name if is_fallback else None,
                    )
                except AIProviderError as exc:
                    last_error = exc
                    can_retry = exc.retryable and attempt_idx < max_tries - 1
                    if can_retry:
                        wait = self.config.retry_backoff_seconds * (2**attempt_idx)
                        if (
                            isinstance(exc, AIRateLimitError)
                            and exc.retry_after_seconds is not None
                        ):
                            wait = exc.retry_after_seconds
                        wait = min(wait, self.config.max_retry_wait_seconds)
                        if wait > 0:
                            self._sleep(wait)
                        continue
                    # Move to next explicitly configured fallback (if allowed)
                    if not exc.fallback_eligible:
                        elapsed_ms = int((time.perf_counter() - started_all) * 1000)
                        self._emit_log(
                            AIExecutionRecord(
                                task_type=task_key,
                                provider=exc.provider,
                                model=exc.model,
                                prompt_version=prompt_version,
                                status="failed",
                                latency_ms=elapsed_ms,
                                attempts=total_attempts,
                                fallback_used=is_fallback,
                                fallback_from=primary_name if is_fallback else None,
                                error_summary=str(exc)[:480],
                            )
                        )
                        raise exc
                    break

        elapsed_ms = int((time.perf_counter() - started_all) * 1000)
        final_error = last_error or AIProviderError(
            "All configured AI providers failed.",
            provider=primary_name,
        )
        self._emit_log(
            AIExecutionRecord(
                task_type=task_key,
                provider=final_error.provider,
                model=final_error.model,
                prompt_version=prompt_version,
                status="failed",
                latency_ms=elapsed_ms,
                attempts=total_attempts,
                fallback_used=final_error.provider != primary_name,
                fallback_from=primary_name if final_error.provider != primary_name else None,
                error_summary=str(final_error)[:480],
            )
        )
        raise final_error

    def generate_text(
        self,
        prompt: str,
        *,
        task: AITask | str = AITask.GENERAL,
        system: str | None = None,
        temperature: float = 0.2,
        prompt_version: str = "v1",
    ) -> LLMTextResult:
        task_key = task.value if isinstance(task, AITask) else str(task)
        route = self.config.task_routes.get(task_key)
        temp = route.temperature if (route and route.temperature is not None) else temperature

        raw, attempts, fb_used, fb_from = self._execute_with_retry_and_fallback(
            task=task_key,
            prompt_version=prompt_version,
            invoker=lambda provider, model: provider.generate_text(
                prompt,
                system=system,
                model=model,
                temperature=temp,
            ),
        )
        assert isinstance(raw, LLMTextResult)
        return LLMTextResult(
            text=raw.text,
            provider=raw.provider,
            model=raw.model,
            latency_ms=raw.latency_ms,
            input_tokens=raw.input_tokens,
            output_tokens=raw.output_tokens,
            attempts=attempts,
            fallback_used=fb_used,
            fallback_from=fb_from,
            raw_metadata=raw.raw_metadata,
        )

    def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        *,
        task: AITask | str = AITask.GENERAL,
        system: str | None = None,
        temperature: float = 0.1,
        prompt_version: str = "v1",
    ) -> LLMStructuredResult[T]:
        task_key = task.value if isinstance(task, AITask) else str(task)
        route = self.config.task_routes.get(task_key)
        temp = route.temperature if (route and route.temperature is not None) else temperature

        raw, attempts, fb_used, fb_from = self._execute_with_retry_and_fallback(
            task=task_key,
            prompt_version=prompt_version,
            invoker=lambda provider, model: provider.generate_structured(
                prompt,
                schema,
                system=system,
                model=model,
                temperature=temp,
            ),
        )
        assert isinstance(raw, LLMStructuredResult)
        return LLMStructuredResult(
            data=raw.data,
            provider=raw.provider,
            model=raw.model,
            latency_ms=raw.latency_ms,
            input_tokens=raw.input_tokens,
            output_tokens=raw.output_tokens,
            attempts=attempts,
            fallback_used=fb_used,
            fallback_from=fb_from,
            raw_metadata=raw.raw_metadata,
        )

    def list_provider_statuses(self) -> list[ProviderHealth]:
        statuses: list[ProviderHealth] = []
        for name in list_registered_providers():
            try:
                provider = self._get_provider(name)
                statuses.append(provider.health_check())
            except AIProviderError as exc:
                statuses.append(
                    ProviderHealth(
                        provider=name,
                        model="",
                        available=False,
                        configured=False,
                        is_mock=False,
                        detail=str(exc),
                    )
                )
        return statuses

    def get_task_routing_map(self) -> dict[str, list[dict[str, str | None]]]:
        return {
            task.value: [{"provider": p, "model": m} for p, m in self.resolve_chain(task)]
            for task in AITask
        }
