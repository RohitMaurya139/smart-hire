from __future__ import annotations

import json

import httpx
import pytest
from app.core.config import Settings
from app.services.ai_service import create_ai_router
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy.orm import Session
from tests.conftest import register_workspace

from ai_engine import (
    AIConfigurationError,
    AIExecutionRecord,
    AIInvalidOutputError,
    AIQuotaExhaustedError,
    AIRateLimitError,
    AIRouterConfig,
    AITask,
    LLMRouter,
    LLMStructuredResult,
    LLMTextResult,
    ProviderConfig,
    ProviderHealth,
    ProviderMetadata,
    TaskRoute,
    get_llm_provider,
    list_registered_providers,
    register_openai_compatible_provider,
)
from ai_engine.providers.gemini import GeminiProvider
from ai_engine.providers.groq import GroqProvider
from ai_engine.providers.nvidia import NvidiaProvider


class SampleExtraction(BaseModel):
    summary: str = "default"
    skills: list[str] = []


class _StubProvider:
    def __init__(
        self,
        name: str,
        model: str,
        outcomes: list[LLMTextResult | Exception],
    ) -> None:
        self.name = name
        self.default_model = model
        self._outcomes = list(outcomes)
        self.calls: list[str | None] = []

    def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.2,
    ) -> LLMTextResult:
        self.calls.append(model)
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def generate_structured(
        self,
        prompt: str,
        schema: type[SampleExtraction],
        *,
        system: str | None = None,
        model: str | None = None,
        temperature: float = 0.1,
    ) -> LLMStructuredResult[SampleExtraction]:
        self.calls.append(model)
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return LLMStructuredResult(
            data=schema(summary=outcome.text, skills=["Python"]),
            provider=self.name,
            model=model or self.default_model,
        )

    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider=self.name,
            default_model=self.default_model,
            supports_structured_output=True,
        )

    def health_check(self) -> ProviderHealth:
        return ProviderHealth(
            provider=self.name,
            model=self.default_model,
            available=True,
            configured=True,
            is_mock=False,
            detail="stub ready",
        )


def test_mock_provider_text_and_structured() -> None:
    provider = get_llm_provider("mock")
    health = provider.health_check()
    assert health.available is True
    assert health.is_mock is True

    text_res = provider.generate_text("Draft interview notes for Backend Engineer")
    assert text_res.provider == "mock"
    assert "MOCK AI RESPONSE" in text_res.text

    structured = provider.generate_structured("Extract", SampleExtraction)
    assert structured.data.summary == "default"


def test_unknown_provider_raises_configuration_error() -> None:
    with pytest.raises(AIConfigurationError):
        get_llm_provider("nonexistent_paid_vendor")


def test_gemini_adapter_sends_header_key_and_parses_structured_output() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["key_header"] = request.headers.get("x-goog-api-key")
        body = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {"summary": "Python backend", "skills": ["FastAPI"]}
                                )
                            }
                        ]
                    }
                }
            ],
            "usageMetadata": {"promptTokenCount": 42, "candidatesTokenCount": 18},
        }
        return httpx.Response(200, json=body)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = GeminiProvider(api_key="test-gemini-secret", http_client=client)
    result = provider.generate_structured("Parse synthetic resume", SampleExtraction)

    assert "test-gemini-secret" not in str(captured["url"])
    assert captured["key_header"] == "test-gemini-secret"
    assert result.data.summary == "Python backend"
    assert result.input_tokens == 42
    assert result.output_tokens == 18


def test_gemini_quota_exhausted_classified_non_retryable() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            429,
            json={"error": {"message": "Quota exceeded for RESOURCE_EXHAUSTED daily limit."}},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = GeminiProvider(api_key="k", http_client=client)
    with pytest.raises(AIQuotaExhaustedError) as exc_info:
        provider.generate_text("hello")
    assert exc_info.value.retryable is False
    assert exc_info.value.fallback_eligible is True


def test_groq_adapter_rate_limit_header_and_nvidia_invalid_json() -> None:
    def groq_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            429,
            headers={"retry-after": "2.5"},
            json={"error": {"message": "Rate limit reached"}},
        )

    groq = GroqProvider(
        api_key="gsk_test",
        http_client=httpx.Client(transport=httpx.MockTransport(groq_handler)),
    )
    with pytest.raises(AIRateLimitError) as rl:
        groq.generate_text("ping")
    assert rl.value.retry_after_seconds == 2.5

    def nvidia_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "not valid json {{"}}]},
        )

    nvidia = NvidiaProvider(
        api_key="nvapi-test",
        http_client=httpx.Client(transport=httpx.MockTransport(nvidia_handler)),
    )
    with pytest.raises(AIInvalidOutputError):
        nvidia.generate_structured("extract", SampleExtraction)


def test_router_task_routing_retry_and_explicit_fallback() -> None:
    sleeps: list[float] = []
    logged: list[AIExecutionRecord] = []

    gemini_stub = _StubProvider(
        "gemini",
        "gemini-2.5-flash",
        [
            AIRateLimitError("slow down", provider="gemini", retry_after_seconds=0.5),
            LLMTextResult(text="recovered on retry", provider="gemini", model="gemini-custom"),
        ],
    )
    groq_stub = _StubProvider(
        "groq",
        "openai/gpt-oss-20b",
        [
            AIQuotaExhaustedError("daily cap hit", provider="groq"),
        ],
    )
    nvidia_stub = _StubProvider(
        "nvidia",
        "meta/llama-3.3-70b-instruct",
        [
            LLMTextResult(
                text="fallback ok",
                provider="nvidia",
                model="meta/llama-3.3-70b-instruct",
            ),
        ],
    )

    cfg = AIRouterConfig(
        default_provider="groq",
        fallback_providers=("nvidia",),
        max_retries_per_provider=1,
        retry_backoff_seconds=0.2,
        task_routes={
            AITask.RESUME_EXTRACTION.value: TaskRoute(provider="gemini", model="gemini-custom"),
        },
        providers={
            "gemini": ProviderConfig(name="gemini", api_key="k1"),
            "groq": ProviderConfig(name="groq", api_key="k2"),
            "nvidia": ProviderConfig(name="nvidia", api_key="k3"),
        },
    )
    router = LLMRouter(
        cfg,
        providers_override={"gemini": gemini_stub, "groq": groq_stub, "nvidia": nvidia_stub},
        execution_logger=logged.append,
        sleep_fn=sleeps.append,
    )

    # 1. Task-routed retry on transient 429
    r1 = router.generate_text("resume text", task=AITask.RESUME_EXTRACTION)
    assert r1.provider == "gemini"
    assert r1.model == "gemini-custom"
    assert r1.attempts == 2
    assert r1.fallback_used is False
    assert sleeps == [0.5]

    # 2. Quota exhausted skips retries and uses explicit fallback
    r2 = router.generate_text("draft questions", task=AITask.INTERVIEW_PREPARATION)
    assert r2.provider == "nvidia"
    assert r2.fallback_used is True
    assert r2.fallback_from == "groq"
    assert len(groq_stub.calls) == 1  # skipped retries on quota exhaustion
    assert len(logged) == 2
    assert logged[1].fallback_from == "groq"


def test_router_does_not_silently_fallback_when_none_configured() -> None:
    groq_stub = _StubProvider(
        "groq",
        "openai/gpt-oss-20b",
        [AIQuotaExhaustedError("daily cap hit", provider="groq")],
    )
    cfg = AIRouterConfig(default_provider="groq", fallback_providers=())
    router = LLMRouter(cfg, providers_override={"groq": groq_stub})
    with pytest.raises(AIQuotaExhaustedError):
        router.generate_text("hello")


def test_registry_allows_registering_future_openai_compatible_provider() -> None:
    register_openai_compatible_provider(
        "custom_free_demo",
        default_base_url="https://example.com/v1",
        default_model="demo-model-1",
    )
    assert "custom_free_demo" in list_registered_providers()
    provider = get_llm_provider("custom_free_demo", api_key="")
    assert provider.health_check().configured is False


def test_ai_providers_status_and_tenant_scoped_ai_runs_api(
    client: TestClient,
    db_session: Session,
) -> None:
    _, headers_a, data_a = register_workspace(
        client,
        full_name="Owner A",
        email="ai-owner-a@example.com",
        organization_name="AI Org Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Owner B",
        email="ai-owner-b@example.com",
        organization_name="AI Org Beta",
    )

    # Provider status endpoint exposes readiness metadata without secret keys
    status_res = client.get("/api/v1/ai/providers", headers=headers_a)
    assert status_res.status_code == 200
    body = status_res.json()
    assert body["default_provider"] == "mock"
    provider_names = {p["provider"] for p in body["providers"]}
    assert {"mock", "gemini", "groq", "nvidia"}.issubset(provider_names)
    assert all("api_key" not in p for p in body["providers"])
    assert AITask.RESUME_EXTRACTION.value in body["task_routing"]

    # Execute a mock run via centralized service helper -> persisted to Org A `ai_runs`
    org_a_id = str(data_a["organization"]["id"])  # type: ignore[index]
    user_a_id = str(data_a["user"]["id"])  # type: ignore[index]
    settings = Settings(ai_provider="mock")
    llm_router = create_ai_router(
        db=db_session,
        organization_id=org_a_id,
        triggered_by_id=user_a_id,
        settings=settings,
    )
    llm_router.generate_text("Summarize job requirements", task=AITask.JOB_ANALYSIS)

    runs_a = client.get("/api/v1/ai/runs", headers=headers_a).json()
    assert runs_a["total"] == 1
    assert runs_a["items"][0]["provider"] == "mock"
    assert runs_a["items"][0]["task_type"] == "job_analysis"

    # Org B MUST NOT see Org A's AI execution logs
    runs_b = client.get("/api/v1/ai/runs", headers=headers_b).json()
    assert runs_b["total"] == 0
