from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Ensure monorepo root is importable for `ai_engine`
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.api.v1.router import api_v1_router  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.core.exceptions import AppError  # noqa: E402
from app.core.logging import configure_logging  # noqa: E402
from app.core.security_middleware import (  # noqa: E402
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
    validate_production_settings,
)
from app.db.base import Base  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.models import entities as _entities  # noqa: E402, F401
from app.services.ai_service import create_ai_router  # noqa: E402


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    validate_production_settings(
        app_env=settings.app_env,
        jwt_secret_key=settings.jwt_secret_key,
    )
    # In local development only, auto-create missing tables for zero-friction boot.
    # For PostgreSQL production/staging environments, run `alembic upgrade head`.
    if settings.app_env == "development":
        Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Multi-tenant AI-powered ATS & recruitment workflow automation API.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept"],
    )
    app.add_middleware(
        SecurityHeadersMiddleware,
        is_production=settings.app_env.strip().lower() == "production",
    )
    app.add_middleware(
        RateLimitMiddleware,
        enabled=settings.rate_limit_enabled,
        auth_limit_per_minute=settings.rate_limit_auth_per_minute,
        public_apply_limit_per_minute=settings.rate_limit_public_apply_per_minute,
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_request, exc: AppError) -> JSONResponse:  # type: ignore[no-untyped-def]
        content = exc.detail if isinstance(exc.detail, dict) else {"detail": str(exc.detail)}
        return JSONResponse(status_code=exc.status_code, content=content)

    @app.get("/health", tags=["Health"])
    @app.get(f"{settings.api_v1_prefix}/health", tags=["Health"])
    def health_check() -> dict[str, object]:
        llm_router = create_ai_router(settings=settings)
        statuses = {s.provider: s for s in llm_router.list_provider_statuses()}
        primary = statuses.get(llm_router.config.default_provider)
        return {
            "status": "ok",
            "app": settings.app_name,
            "environment": settings.app_env,
            "ai_provider": llm_router.config.default_provider,
            "ai_model": primary.model if primary else "",
            "ai_available": primary.available if primary else False,
            "ai_fallback_providers": list(llm_router.config.fallback_providers),
            "ai_registered_providers": list(statuses.keys()),
            "database_dialect": engine.dialect.name,
        }

    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
