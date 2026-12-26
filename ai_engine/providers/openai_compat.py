from __future__ import annotations

import json
import re
import time
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from ai_engine.providers.base import (
    AIConfigurationError,
    AIInvalidModelError,
    AIInvalidOutputError,
    AIProviderError,
    AIProviderUnavailableError,
    AIQuotaExhaustedError,
    AIRateLimitError,
    LLMStructuredResult,
    LLMTextResult,
    ProviderHealth,
    ProviderMetadata,
)

T = TypeVar("T", bound=BaseModel)

_CODE_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)
_QUOTA_HINTS = (
    "quota",
    "daily limit",
    "tokens per day",
    "requests per day",
    "tpd",
    "rpd",
    "billing",
    "insufficient_quota",
    "resource_exhausted",
)


def parse_retry_after(header_value: str | None) -> float | None:
    if not header_value:
        return None
    try:
        seconds = float(header_value.strip())
        return max(0.0, seconds)
    except ValueError:
        return None


def extract_json_object(raw_text: str) -> str:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = _CODE_FENCE_RE.sub("", cleaned).strip()
    return cleaned


def classify_http_error(
    response: httpx.Response,
    *,
    provider: str,
    model: str,
) -> AIProviderError:
    status = response.status_code
    body_text = ""
    try:
        body_json = response.json()
        err = body_json.get("error", {})
        if isinstance(err, dict):
            body_text = str(err.get("message", ""))
        else:
            body_text = str(err)
    except Exception:
        body_text = response.text[:240]

    lower = body_text.lower()
    if status in (401, 403):
        return AIConfigurationError(
            f"{provider} rejected credentials (HTTP {status}). Verify API key configuration.",
            provider=provider,
            model=model,
        )
    if status == 404 or "model_not_found" in lower or "does not exist" in lower:
        return AIInvalidModelError(
            f"{provider} model '{model}' was not found or is unavailable for this account "
            f"(HTTP {status}). No alternate model was selected automatically.",
            provider=provider,
            model=model,
        )
    if status == 429:
        retry_after = parse_retry_after(response.headers.get("retry-after"))
        if any(hint in lower for hint in _QUOTA_HINTS):
            return AIQuotaExhaustedError(
                f"{provider} free-tier quota exhausted (HTTP 429).",
                provider=provider,
                model=model,
            )
        return AIRateLimitError(
            f"{provider} rate limit exceeded (HTTP 429).",
            provider=provider,
            model=model,
            retry_after_seconds=retry_after,
        )
    if status in (500, 502, 503, 504):
        return AIProviderUnavailableError(
            f"{provider} upstream unavailable (HTTP {status}).",
            provider=provider,
            model=model,
            status_code=status,
        )
    return AIProviderError(
        f"{provider} request failed (HTTP {status}).",
        provider=provider,
        model=model,
        status_code=status,
        retryable=False,
        fallback_eligible=True,
    )


class OpenAICompatibleProvider:
    """Reusable zero-extra-SDK adapter for any OpenAI-compatible `/chat/completions` endpoint.

    Powers Groq, NVIDIA NIM, and any future free OpenAI-compatible provider added to the registry.
    """

    def __init__(
        self,
        *,
        name: str,
        api_key: str,
        base_url: str,
        default_model: str,
        timeout_seconds: float = 30.0,
        structured_output_mode: str = "json_object",
        free_tier_summary: str = "",
        privacy_warning: str = "",
        commercial_use_allowed_free: bool = False,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.name = name
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model.strip()
        self.timeout_seconds = timeout_seconds
        self.structured_output_mode = structured_output_mode
        self.free_tier_summary = free_tier_summary
        self.privacy_warning = privacy_warning
        self.commercial_use_allowed_free = commercial_use_allowed_free
        self._http_client = http_client

    def _require_configured(self, active_model: str) -> None:
        if not self.api_key:
            raise AIConfigurationError(
                f"{self.name} API key is not configured in backend environment.",
                provider=self.name,
                model=active_model,
            )
        if not active_model:
            raise AIConfigurationError(
                f"{self.name} model ID is not configured.",
                provider=self.name,
                model=active_model,
            )

    def _post_chat(
        self,
        payload: dict[str, Any],
        *,
        active_model: str,
    ) -> tuple[dict[str, Any], int]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        started = time.perf_counter()
        try:
            if self._http_client is not None:
                response = self._http_client.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout_seconds,
                )
            else:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.post(url, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            raise AIProviderUnavailableError(
                f"{self.name} request timed out after {self.timeout_seconds}s.",
                provider=self.name,
                model=active_model,
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderUnavailableError(
                f"{self.name} network error: {type(exc).__name__}.",
                provider=self.name,
                model=active_model,
            ) from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        if response.status_code >= 400:
            raise classify_http_error(response, provider=self.name, model=active_model)
        try:
            return response.json(), latency_ms
        except ValueError as exc:
            raise AIInvalidOutputError(
                f"{self.name} returned non-JSON HTTP body.",
                provider=self.name,
                model=active_model,
            ) from exc

    @staticmethod
    def _extract_content_and_usage(
        data: dict[str, Any],
        *,
        provider: str,
        model: str,
    ) -> tuple[str, int | None, int | None]:
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise AIInvalidOutputError(
                f"{provider} response missing choices.",
                provider=provider,
                model=model,
            )
        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise AIInvalidOutputError(
                f"{provider} response missing text content.",
                provider=provider,
                model=model,
            )
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        in_tok = usage.get("prompt_tokens") if isinstance(usage.get("prompt_tokens"), int) else None
        out_tok = (
            usage.get("completion_tokens")
            if isinstance(usage.get("completion_tokens"), int)
            else None
        )
        return content, in_tok, out_tok

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
    ) -> LLMTextResult:
        active_model = (model or self.default_model).strip()
        self._require_configured(active_model)
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: dict[str, Any] = {
            "model": active_model,
            "messages": messages,
            "temperature": temperature,
        }
        data, latency_ms = self._post_chat(payload, active_model=active_model)
        text, in_tok, out_tok = self._extract_content_and_usage(
            data,
            provider=self.name,
            model=active_model,
        )
        return LLMTextResult(
            text=text,
            provider=self.name,
            model=active_model,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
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
        active_model = (model or self.default_model).strip()
        self._require_configured(active_model)
        json_schema = schema.model_json_schema()

        schema_instruction = (
            "Return ONLY a valid JSON object strictly matching this JSON Schema:\n"
            f"{json.dumps(json_schema)}"
        )
        full_system = f"{system}\n\n{schema_instruction}" if system else schema_instruction
        messages = [
            {"role": "system", "content": full_system},
            {"role": "user", "content": prompt},
        ]

        payload: dict[str, Any] = {
            "model": active_model,
            "messages": messages,
            "temperature": temperature,
        }
        if self.structured_output_mode == "json_schema":
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": True,
                    "schema": json_schema,
                },
            }
        elif self.structured_output_mode == "json_object":
            payload["response_format"] = {"type": "json_object"}

        data, latency_ms = self._post_chat(payload, active_model=active_model)
        raw_text, in_tok, out_tok = self._extract_content_and_usage(
            data,
            provider=self.name,
            model=active_model,
        )
        cleaned = extract_json_object(raw_text)
        try:
            parsed = schema.model_validate_json(cleaned)
        except ValidationError as exc:
            raise AIInvalidOutputError(
                f"{self.name} output failed Pydantic validation for {schema.__name__}.",
                provider=self.name,
                model=active_model,
            ) from exc

        return LLMStructuredResult(
            data=parsed,
            provider=self.name,
            model=active_model,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
        )

    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider=self.name,
            default_model=self.default_model,
            supports_structured_output=True,
            structured_output_mode=self.structured_output_mode,
            is_mock=False,
            base_url=self.base_url,
            free_tier_summary=self.free_tier_summary,
            privacy_warning=self.privacy_warning,
            commercial_use_allowed_free=self.commercial_use_allowed_free,
        )

    def health_check(self) -> ProviderHealth:
        configured = bool(self.api_key and self.default_model)
        detail = (
            f"Configured ({self.default_model}). Verify live quota in provider dashboard."
            if configured
            else f"Not configured — set API key env var to enable '{self.name}'."
        )
        return ProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=configured,
            configured=configured,
            is_mock=False,
            detail=detail,
            free_tier_summary=self.free_tier_summary,
            privacy_warning=self.privacy_warning,
        )

    def list_models(self) -> list[str]:
        """Discover available model IDs from `{base_url}/models` (metadata only, zero inference)."""
        if not self.api_key:
            raise AIConfigurationError(
                f"{self.name} API key is not configured for model discovery.",
                provider=self.name,
                model=self.default_model,
            )
        url = f"{self.base_url}/models"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
        }
        try:
            if self._http_client is not None:
                response = self._http_client.get(
                    url,
                    headers=headers,
                    timeout=self.timeout_seconds,
                )
            else:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    response = client.get(url, headers=headers)
        except httpx.TimeoutException as exc:
            raise AIProviderUnavailableError(
                f"{self.name} model discovery timed out after {self.timeout_seconds}s.",
                provider=self.name,
                model=self.default_model,
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderUnavailableError(
                f"{self.name} model discovery network error: {type(exc).__name__}.",
                provider=self.name,
                model=self.default_model,
            ) from exc

        if response.status_code >= 400:
            raise classify_http_error(response, provider=self.name, model=self.default_model)
        try:
            data = response.json()
        except ValueError as exc:
            raise AIInvalidOutputError(
                f"{self.name} model discovery returned non-JSON body.",
                provider=self.name,
                model=self.default_model,
            ) from exc

        rows = data.get("data", []) if isinstance(data, dict) else []
        ids = sorted(
            {str(row["id"]).strip() for row in rows if isinstance(row, dict) and row.get("id")}
        )
        return ids
