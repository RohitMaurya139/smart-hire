from __future__ import annotations

import json
import time
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from ai_engine.providers.base import (
    AIConfigurationError,
    AIInvalidOutputError,
    AIProviderUnavailableError,
    LLMStructuredResult,
    LLMTextResult,
    ProviderHealth,
    ProviderMetadata,
)
from ai_engine.providers.openai_compat import classify_http_error, extract_json_object

T = TypeVar("T", bound=BaseModel)

DEFAULT_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"


def _strip_unsupported_gemini_schema_keys(node: Any) -> Any:
    """Clean Pydantic JSON Schema fields that Gemini REST `responseSchema` may reject."""
    if isinstance(node, list):
        return [_strip_unsupported_gemini_schema_keys(item) for item in node]
    if isinstance(node, dict):
        cleaned: dict[str, Any] = {}
        for key, value in node.items():
            if key in ("$defs", "title", "additionalProperties", "default"):
                continue
            cleaned[key] = _strip_unsupported_gemini_schema_keys(value)
        return cleaned
    return node


class GeminiProvider:
    """Google Gemini API free-tier REST adapter.

    Sends the API key exclusively in the `x-goog-api-key` header (never in URL query params)
    so keys are not leaked to proxy/access logs.
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str = DEFAULT_GEMINI_MODEL,
        base_url: str = DEFAULT_GEMINI_BASE_URL,
        timeout_seconds: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.name = "gemini"
        self.api_key = api_key.strip()
        self.default_model = (model or DEFAULT_GEMINI_MODEL).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._http_client = http_client

    def _require_configured(self, active_model: str) -> None:
        if not self.api_key:
            raise AIConfigurationError(
                "GEMINI_API_KEY is not configured in backend environment.",
                provider=self.name,
                model=active_model,
            )

    def _post_generate(
        self,
        payload: dict[str, Any],
        *,
        active_model: str,
    ) -> tuple[dict[str, Any], int]:
        url = f"{self.base_url}/models/{active_model}:generateContent"
        headers = {
            "x-goog-api-key": self.api_key,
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
                f"gemini request timed out after {self.timeout_seconds}s.",
                provider=self.name,
                model=active_model,
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderUnavailableError(
                f"gemini network error: {type(exc).__name__}.",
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
                "gemini returned non-JSON HTTP body.",
                provider=self.name,
                model=active_model,
            ) from exc

    @staticmethod
    def _extract_text_and_usage(
        data: dict[str, Any],
        *,
        model: str,
    ) -> tuple[str, int | None, int | None]:
        candidates = data.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise AIInvalidOutputError(
                "gemini response missing candidates.",
                provider="gemini",
                model=model,
            )
        content = candidates[0].get("content", {}) if isinstance(candidates[0], dict) else {}
        parts = content.get("parts")
        if not isinstance(parts, list) or not parts:
            raise AIInvalidOutputError(
                "gemini response missing content parts.",
                provider="gemini",
                model=model,
            )
        text = "".join(str(p.get("text", "")) for p in parts if isinstance(p, dict)).strip()
        if not text:
            raise AIInvalidOutputError(
                "gemini response returned empty text.",
                provider="gemini",
                model=model,
            )
        usage = data.get("usageMetadata") if isinstance(data.get("usageMetadata"), dict) else {}
        in_tok = (
            usage.get("promptTokenCount")
            if isinstance(usage.get("promptTokenCount"), int)
            else None
        )
        out_tok = (
            usage.get("candidatesTokenCount")
            if isinstance(usage.get("candidatesTokenCount"), int)
            else None
        )
        return text, in_tok, out_tok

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
        payload: dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        if system:
            payload["systemInstruction"] = {"parts": [{"text": system}]}

        data, latency_ms = self._post_generate(payload, active_model=active_model)
        text, in_tok, out_tok = self._extract_text_and_usage(data, model=active_model)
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
        raw_schema = schema.model_json_schema()
        cleaned_schema = _strip_unsupported_gemini_schema_keys(raw_schema)
        schema_note = (
            f"Return ONLY a valid JSON object matching this schema:\n{json.dumps(raw_schema)}"
        )
        full_system = f"{system}\n\n{schema_note}" if system else schema_note
        payload: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": full_system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
            },
        }
        # Only attach responseSchema when there are no unresolved $ref definitions
        if "$defs" not in raw_schema:
            payload["generationConfig"]["responseSchema"] = cleaned_schema

        data, latency_ms = self._post_generate(payload, active_model=active_model)
        raw_text, in_tok, out_tok = self._extract_text_and_usage(data, model=active_model)
        try:
            parsed = schema.model_validate_json(extract_json_object(raw_text))
        except ValidationError as exc:
            raise AIInvalidOutputError(
                f"gemini output failed Pydantic validation for {schema.__name__}.",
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
            structured_output_mode="native_json_schema",
            is_mock=False,
            base_url=self.base_url,
            free_tier_summary=(
                "Google AI Studio free tier applies to eligible models (e.g. gemini-3.8-flash; "
                "gemini-helium is lightweight testing / paid $1.50/$7.50 per 1M). "
                "Verify live limits in AI Studio."
            ),
            privacy_warning=(
                "On Gemini free tier, prompts/outputs may be used to improve products. "
                "Use synthetic data during dev; obtain review & consent before real resumes."
            ),
            commercial_use_allowed_free=False,
        )

    def health_check(self) -> ProviderHealth:
        configured = bool(self.api_key and self.default_model)
        detail = (
            f"Configured ({self.default_model}). Verify live quota in Google AI Studio."
            if configured
            else "Not configured — set GEMINI_API_KEY in backend .env."
        )
        return ProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=configured,
            configured=configured,
            is_mock=False,
            detail=detail,
            free_tier_summary=self.get_metadata().free_tier_summary,
            privacy_warning=self.get_metadata().privacy_warning,
        )

    def list_models(self) -> list[str]:
        """Discover available Gemini models via `GET /models` using header auth."""
        if not self.api_key:
            raise AIConfigurationError(
                "GEMINI_API_KEY is not configured for model discovery.",
                provider=self.name,
                model=self.default_model,
            )
        headers = {
            "x-goog-api-key": self.api_key,
            "Accept": "application/json",
        }
        ids: set[str] = set()
        page_token: str | None = None
        for _ in range(10):  # bounded pagination guard
            url = f"{self.base_url}/models?pageSize=200"
            if page_token:
                url = f"{url}&pageToken={page_token}"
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
                    f"gemini model discovery timed out after {self.timeout_seconds}s.",
                    provider=self.name,
                    model=self.default_model,
                ) from exc
            except httpx.RequestError as exc:
                raise AIProviderUnavailableError(
                    f"gemini model discovery network error: {type(exc).__name__}.",
                    provider=self.name,
                    model=self.default_model,
                ) from exc

            if response.status_code >= 400:
                raise classify_http_error(response, provider=self.name, model=self.default_model)
            try:
                data = response.json()
            except ValueError as exc:
                raise AIInvalidOutputError(
                    "gemini model discovery returned non-JSON body.",
                    provider=self.name,
                    model=self.default_model,
                ) from exc

            rows = data.get("models", []) if isinstance(data, dict) else []
            for row in rows:
                if isinstance(row, dict) and row.get("name"):
                    raw_name = str(row["name"]).strip()
                    ids.add(raw_name.removeprefix("models/"))
            page_token = data.get("nextPageToken") if isinstance(data, dict) else None
            if not page_token:
                break
        return sorted(ids)
