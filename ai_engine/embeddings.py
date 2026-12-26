from __future__ import annotations

import hashlib
import math
import time
from dataclasses import dataclass
from typing import Literal, Protocol

import httpx

from ai_engine.providers.base import (
    AIConfigurationError,
    AIInvalidOutputError,
    AIProviderUnavailableError,
)
from ai_engine.providers.openai_compat import classify_http_error

DEFAULT_GEMINI_EMBEDDING_MODEL = "gemini-embedding-001"
DEFAULT_NVIDIA_EMBEDDING_MODEL = "nvidia/nemotron-3.5-embed-8b"
DEFAULT_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

EmbeddingInputType = Literal["query", "passage"]


@dataclass(frozen=True)
class EmbeddingResult:
    vector: list[float]
    provider: str
    model: str
    dimensions: int
    latency_ms: int = 0


@dataclass(frozen=True)
class EmbeddingProviderHealth:
    provider: str
    model: str
    available: bool
    configured: bool
    is_mock: bool
    detail: str
    privacy_warning: str = ""


class BaseEmbeddingProvider(Protocol):
    name: str
    default_model: str

    def embed_text(
        self,
        text: str,
        *,
        input_type: EmbeddingInputType = "passage",
        model: str | None = None,
    ) -> EmbeddingResult: ...

    def health_check(self) -> EmbeddingProviderHealth: ...


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Pure-Python cosine similarity (zero numpy dependency for MVP)."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b, strict=True))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


class MockEmbeddingProvider:
    """Deterministic zero-cost local embedding provider for dev and automated tests."""

    def __init__(self, model: str = "mock-embed-v1", dimensions: int = 32) -> None:
        self.name = "mock"
        self.default_model = model or "mock-embed-v1"
        self.dimensions = max(4, dimensions)

    def embed_text(
        self,
        text: str,
        *,
        input_type: EmbeddingInputType = "passage",
        model: str | None = None,
    ) -> EmbeddingResult:
        started = time.perf_counter()
        active_model = model or self.default_model
        vec = [0.0] * self.dimensions
        tokens = [t.lower() for t in text.split() if t.strip()] or ["empty"]
        for tok in tokens:
            digest = hashlib.sha256(tok.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:2], "big") % self.dimensions
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        unit_vec = [round(v / norm, 6) for v in vec]
        return EmbeddingResult(
            vector=unit_vec,
            provider=self.name,
            model=active_model,
            dimensions=self.dimensions,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )

    def health_check(self) -> EmbeddingProviderHealth:
        return EmbeddingProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=True,
            configured=True,
            is_mock=True,
            detail="Deterministic local mock embeddings ready (₹0, zero network).",
            privacy_warning="No external data transmission.",
        )


class GeminiEmbeddingProvider:
    """Google Gemini Embeddings REST adapter (`gemini-embedding-001`).

    Sends the API key exclusively in the `x-goog-api-key` header.
    """

    def __init__(
        self,
        *,
        api_key: str,
        model: str = DEFAULT_GEMINI_EMBEDDING_MODEL,
        base_url: str = DEFAULT_GEMINI_BASE_URL,
        timeout_seconds: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.name = "gemini"
        self.api_key = api_key.strip()
        self.default_model = (model or DEFAULT_GEMINI_EMBEDDING_MODEL).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._http_client = http_client

    def embed_text(
        self,
        text: str,
        *,
        input_type: EmbeddingInputType = "passage",
        model: str | None = None,
    ) -> EmbeddingResult:
        active_model = (model or self.default_model).strip()
        if not self.api_key:
            raise AIConfigurationError(
                "GEMINI_API_KEY is not configured for Gemini embeddings.",
                provider=self.name,
                model=active_model,
            )
        task_type = "RETRIEVAL_QUERY" if input_type == "query" else "RETRIEVAL_DOCUMENT"
        url = f"{self.base_url}/models/{active_model}:embedContent"
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        payload = {
            "model": f"models/{active_model}",
            "content": {"parts": [{"text": text}]},
            "taskType": task_type,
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
                f"gemini embeddings timed out after {self.timeout_seconds}s.",
                provider=self.name,
                model=active_model,
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderUnavailableError(
                f"gemini embeddings network error: {type(exc).__name__}.",
                provider=self.name,
                model=active_model,
            ) from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        if response.status_code >= 400:
            raise classify_http_error(response, provider=self.name, model=active_model)
        data = response.json()
        values = data.get("embedding", {}).get("values") if isinstance(data, dict) else None
        if not isinstance(values, list) or not values:
            raise AIInvalidOutputError(
                "gemini embeddings response missing vector values.",
                provider=self.name,
                model=active_model,
            )
        vec = [float(v) for v in values]
        return EmbeddingResult(
            vector=vec,
            provider=self.name,
            model=active_model,
            dimensions=len(vec),
            latency_ms=latency_ms,
        )

    def health_check(self) -> EmbeddingProviderHealth:
        configured = bool(self.api_key and self.default_model)
        return EmbeddingProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=configured,
            configured=configured,
            is_mock=False,
            detail=(
                f"Configured ({self.default_model}). Verify free quota in Google AI Studio."
                if configured
                else "Not configured — set GEMINI_API_KEY in backend .env."
            ),
            privacy_warning=(
                "Gemini free tier may use submitted text to improve products; "
                "use synthetic/consented data only."
            ),
        )


class NvidiaEmbeddingProvider:
    """NVIDIA NIM Embeddings OpenAI-compatible adapter (`nvidia/nemotron-3.5-embed-8b`)."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str = DEFAULT_NVIDIA_EMBEDDING_MODEL,
        base_url: str = DEFAULT_NVIDIA_BASE_URL,
        timeout_seconds: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.name = "nvidia"
        self.api_key = api_key.strip()
        self.default_model = (model or DEFAULT_NVIDIA_EMBEDDING_MODEL).strip()
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._http_client = http_client

    def embed_text(
        self,
        text: str,
        *,
        input_type: EmbeddingInputType = "passage",
        model: str | None = None,
    ) -> EmbeddingResult:
        active_model = (model or self.default_model).strip()
        if not self.api_key:
            raise AIConfigurationError(
                "NVIDIA_API_KEY is not configured for NVIDIA embeddings.",
                provider=self.name,
                model=active_model,
            )
        url = f"{self.base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        payload = {
            "model": active_model,
            "input": [text],
            "input_type": input_type,
            "encoding_format": "float",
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
                f"nvidia embeddings timed out after {self.timeout_seconds}s.",
                provider=self.name,
                model=active_model,
            ) from exc
        except httpx.RequestError as exc:
            raise AIProviderUnavailableError(
                f"nvidia embeddings network error: {type(exc).__name__}.",
                provider=self.name,
                model=active_model,
            ) from exc

        latency_ms = int((time.perf_counter() - started) * 1000)
        if response.status_code >= 400:
            raise classify_http_error(response, provider=self.name, model=active_model)
        data = response.json()
        rows = data.get("data") if isinstance(data, dict) else None
        if not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
            raise AIInvalidOutputError(
                "nvidia embeddings response missing data array.",
                provider=self.name,
                model=active_model,
            )
        raw_vec = rows[0].get("embedding")
        if not isinstance(raw_vec, list) or not raw_vec:
            raise AIInvalidOutputError(
                "nvidia embeddings response missing embedding vector.",
                provider=self.name,
                model=active_model,
            )
        vec = [float(v) for v in raw_vec]
        return EmbeddingResult(
            vector=vec,
            provider=self.name,
            model=active_model,
            dimensions=len(vec),
            latency_ms=latency_ms,
        )

    def health_check(self) -> EmbeddingProviderHealth:
        configured = bool(self.api_key and self.default_model)
        return EmbeddingProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=configured,
            configured=configured,
            is_mock=False,
            detail=(
                f"Configured ({self.default_model}). Non-commercial dev/prototyping only."
                if configured
                else "Not configured — set NVIDIA_API_KEY in backend .env."
            ),
            privacy_warning="Do NOT send real candidate PII to NVIDIA free trial endpoints.",
        )


def get_embedding_provider(
    provider_name: str = "mock",
    *,
    api_key: str | None = None,
    model: str | None = None,
    base_url: str | None = None,
    timeout_seconds: float = 30.0,
) -> BaseEmbeddingProvider:
    normalized = (provider_name or "mock").strip().lower()
    if normalized == "mock":
        return MockEmbeddingProvider(model=model or "mock-embed-v1")
    if normalized == "gemini":
        return GeminiEmbeddingProvider(
            api_key=api_key or "",
            model=model or DEFAULT_GEMINI_EMBEDDING_MODEL,
            base_url=base_url or DEFAULT_GEMINI_BASE_URL,
            timeout_seconds=timeout_seconds,
        )
    if normalized == "nvidia":
        return NvidiaEmbeddingProvider(
            api_key=api_key or "",
            model=model or DEFAULT_NVIDIA_EMBEDDING_MODEL,
            base_url=base_url or DEFAULT_NVIDIA_BASE_URL,
            timeout_seconds=timeout_seconds,
        )
    raise AIConfigurationError(
        f"Unsupported embedding provider '{provider_name}'. Supported: mock, gemini, nvidia",
        provider=normalized or "unknown",
    )
