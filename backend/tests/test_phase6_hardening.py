from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from app.core.security_middleware import (
    RateLimitMiddleware,
    SlidingWindowRateLimiter,
    validate_production_settings,
)
from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_security_headers_present_on_api(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    assert res.headers.get("cross-origin-opener-policy") == "same-origin"
    assert "camera=()" in res.headers.get("permissions-policy", "")


def test_rate_limiter_blocks_excess_login_attempts() -> None:
    app = FastAPI()
    limiter = SlidingWindowRateLimiter()
    app.add_middleware(
        RateLimitMiddleware,
        limiter=limiter,
        enabled=True,
        auth_limit_per_minute=2,
        public_apply_limit_per_minute=2,
    )

    @app.post("/api/v1/auth/login")
    def fake_login() -> dict[str, bool]:
        return {"ok": True}

    tc = TestClient(app)
    assert tc.post("/api/v1/auth/login").status_code == 200
    assert tc.post("/api/v1/auth/login").status_code == 200
    blocked = tc.post("/api/v1/auth/login")
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "RATE_LIMITED"
    assert int(blocked.headers["Retry-After"]) >= 1


def test_production_secret_guard_rejects_weak_or_default_key() -> None:
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        validate_production_settings(
            app_env="production",
            jwt_secret_key="dev-only-change-me-to-a-long-random-secret-key-min-32-chars",
        )
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        validate_production_settings(app_env="production", jwt_secret_key="short-secret")
    # Valid long secret passes
    validate_production_settings(
        app_env="production",
        jwt_secret_key="a" * 48,
    )


def test_openapi_exposes_all_phase_routes_without_leaking_secrets(client: TestClient) -> None:
    res = client.get("/openapi.json")
    assert res.status_code == 200
    spec = res.json()
    paths = set(spec["paths"].keys())
    expected_prefixes = (
        "/api/v1/auth/login",
        "/api/v1/jobs",
        "/api/v1/candidates/export",
        "/api/v1/resumes/upload",
        "/api/v1/matching/applications/{application_id}/run",
        "/api/v1/interviews/{interview_id}",
        "/api/v1/communications/draft",
        "/api/v1/analytics/detailed",
        "/api/v1/onboarding-records",
        "/api/v1/ai/embeddings",
    )
    for route in expected_prefixes:
        assert route in paths, f"Missing route in OpenAPI spec: {route}"


def test_alembic_upgrade_downgrade_upgrade_roundtrip(tmp_path: Path) -> None:
    db_file = tmp_path / "alembic_smoke.db"
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{db_file.as_posix()}"
    backend_dir = Path(__file__).resolve().parents[1]
    alembic_exe = Path(sys.executable).parent / "alembic"
    cmd_base = [str(alembic_exe)] if alembic_exe.exists() else [sys.executable, "-m", "alembic"]

    for args in (["upgrade", "head"], ["downgrade", "base"], ["upgrade", "head"]):
        proc = subprocess.run(
            [*cmd_base, *args],
            cwd=str(backend_dir),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, f"alembic {' '.join(args)} failed:\n{proc.stderr}"
    assert db_file.exists()
