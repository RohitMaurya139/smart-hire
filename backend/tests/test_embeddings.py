from __future__ import annotations

import httpx
import pytest
from app.core.config import Settings
from fastapi.testclient import TestClient
from tests.conftest import register_workspace

from ai_engine import (
    AIConfigurationError,
    AIInvalidOutputError,
    GeminiEmbeddingProvider,
    NvidiaEmbeddingProvider,
    cosine_similarity,
    get_embedding_provider,
)
from ai_engine.providers.gemini import GeminiProvider


def test_mock_embeddings_deterministic_and_cosine_similarity() -> None:
    emb = get_embedding_provider("mock")
    assert emb.health_check().is_mock is True

    a = emb.embed_text("Python FastAPI PostgreSQL")
    b = emb.embed_text("Python FastAPI PostgreSQL")
    c = emb.embed_text("Accounting Excel Payroll")

    assert a.dimensions == 32
    assert a.vector == b.vector
    assert cosine_similarity(a.vector, b.vector) == pytest.approx(1.0, abs=1e-5)
    assert cosine_similarity(a.vector, c.vector) < 0.8


def test_gemini_embedding_adapter_header_auth_and_task_type() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["key_header"] = request.headers.get("x-goog-api-key")
        captured["body"] = request.content.decode("utf-8")
        return httpx.Response(200, json={"embedding": {"values": [0.1, 0.2, 0.3]}})

    provider = GeminiEmbeddingProvider(
        api_key="test-gemini-emb-key",
        model="gemini-embedding-001",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    res = provider.embed_text("Find backend candidates", input_type="query")

    assert "test-gemini-emb-key" not in str(captured["url"])
    assert captured["key_header"] == "test-gemini-emb-key"
    assert "RETRIEVAL_QUERY" in str(captured["body"])
    assert res.model == "gemini-embedding-001"
    assert res.dimensions == 3


def test_nvidia_embedding_adapter_payload_and_validation() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["auth"] = request.headers.get("authorization")
        captured["body"] = request.content.decode("utf-8")
        return httpx.Response(
            200,
            json={"data": [{"embedding": [0.5, -0.5, 0.25, 0.75]}]},
        )

    provider = NvidiaEmbeddingProvider(
        api_key="nvapi-test",
        model="nvidia/nemotron-3.5-embed-8b",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )
    res = provider.embed_text("Senior Python Engineer", input_type="passage")
    assert captured["auth"] == "Bearer nvapi-test"
    assert "nvidia/nemotron-3.5-embed-8b" in str(captured["body"])
    assert res.dimensions == 4

    def bad_handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"data": []})

    bad_provider = NvidiaEmbeddingProvider(
        api_key="nvapi-test",
        http_client=httpx.Client(transport=httpx.MockTransport(bad_handler)),
    )
    with pytest.raises(AIInvalidOutputError):
        bad_provider.embed_text("hi")


def test_unknown_embedding_provider_raises() -> None:
    with pytest.raises(AIConfigurationError):
        get_embedding_provider("paid_unknown_embeddings")


def test_gemini_list_models_follows_pagination() -> None:
    calls = 0

    def paged_handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if "pageToken=page2" in str(request.url):
            return httpx.Response(
                200,
                json={"models": [{"name": "models/gemini-embedding-001"}]},
            )
        return httpx.Response(
            200,
            json={
                "models": [{"name": "models/gemini-3.8-flash"}],
                "nextPageToken": "page2",
            },
        )

    gemini = GeminiProvider(
        api_key="k",
        http_client=httpx.Client(transport=httpx.MockTransport(paged_handler)),
    )
    models = gemini.list_models()
    assert calls == 2
    assert "gemini-3.8-flash" in models
    assert "gemini-embedding-001" in models


def test_embeddings_status_api_never_leaks_keys(client: TestClient) -> None:
    _, headers, _ = register_workspace(
        client,
        full_name="Emb Owner",
        email="emb-owner@example.com",
        organization_name="Emb Org",
    )
    res = client.get("/api/v1/ai/embeddings", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["default_provider"] == "mock"
    names = {p["provider"] for p in body["providers"]}
    assert names == {"mock", "gemini", "nvidia"}
    assert all("api_key" not in p for p in body["providers"])
    # Verify default Settings values match user's selected models
    s = Settings()
    assert s.gemini_embedding_model == "gemini-embedding-001"
    assert s.nvidia_embedding_model == "nvidia/nemotron-3.5-embed-8b"
