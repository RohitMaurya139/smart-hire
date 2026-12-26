from __future__ import annotations

from datetime import datetime

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.schemas.common import ORMBaseSchema, PaginatedResponse
from app.services.ai_service import create_ai_router, list_ai_runs_for_org
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

router = APIRouter(prefix="/ai", tags=["AI Engine"])


class ProviderStatusItem(BaseModel):
    provider: str
    model: str
    available: bool
    configured: bool
    is_mock: bool
    detail: str
    free_tier_summary: str
    privacy_warning: str


class AIProvidersStatusResponse(BaseModel):
    default_provider: str
    fallback_providers: list[str]
    providers: list[ProviderStatusItem]
    task_routing: dict[str, list[dict[str, str | None]]]


class AIRunResponse(ORMBaseSchema):
    id: str
    task_type: str
    provider: str
    model: str
    prompt_version: str
    status: str
    latency_ms: int
    input_tokens: int | None = None
    output_tokens: int | None = None
    error_summary: str | None = None
    created_at: datetime


@router.get("/providers", response_model=AIProvidersStatusResponse)
def get_ai_providers_status(
    ctx: CurrentContext = Depends(get_current_context),
) -> AIProvidersStatusResponse:
    """Return provider readiness, free-tier notes, and task routes. Never exposes API keys."""
    require_role(ctx.role, RECRUITING_ROLES)
    llm_router = create_ai_router()
    statuses = llm_router.list_provider_statuses()
    return AIProvidersStatusResponse(
        default_provider=llm_router.config.default_provider,
        fallback_providers=list(llm_router.config.fallback_providers),
        providers=[
            ProviderStatusItem(
                provider=s.provider,
                model=s.model,
                available=s.available,
                configured=s.configured,
                is_mock=s.is_mock,
                detail=s.detail,
                free_tier_summary=s.free_tier_summary,
                privacy_warning=s.privacy_warning,
            )
            for s in statuses
        ],
        task_routing=llm_router.get_task_routing_map(),
    )


@router.get("/runs", response_model=PaginatedResponse[AIRunResponse])
def list_ai_runs(
    task_type: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> PaginatedResponse[AIRunResponse]:
    """List sanitized AI execution logs scoped strictly to the active organization."""
    require_role(ctx.role, RECRUITING_ROLES)
    items, total = list_ai_runs_for_org(
        db,
        ctx.organization.id,
        task_type=task_type,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse.build(
        items=[AIRunResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
