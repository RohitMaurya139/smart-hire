from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.analytics import AnalyticsOverviewResponse, DetailedAnalyticsResponse
from app.services.analytics_service import AnalyticsService
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_analytics_overview(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> AnalyticsOverviewResponse:
    return AnalyticsService(db).get_overview(org_id=ctx.organization.id, actor_role=ctx.role)


@router.get("/detailed", response_model=DetailedAnalyticsResponse)
def get_detailed_analytics(
    days: int = Query(default=14, ge=7, le=90),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> DetailedAnalyticsResponse:
    return AnalyticsService(db).get_detailed(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        days=days,
    )
