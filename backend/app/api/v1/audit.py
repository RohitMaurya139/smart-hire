from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.schemas.analytics import ActivityLogResponse
from app.schemas.common import PaginatedResponse
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get("/logs", response_model=PaginatedResponse[ActivityLogResponse])
def list_audit_logs(
    entity_type: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ActivityLogResponse]:
    require_role(ctx.role, RECRUITING_ROLES)
    items, total = AuditRepository(db).list_for_org(
        ctx.organization.id,
        page=page,
        page_size=page_size,
        entity_type=entity_type,
    )
    return PaginatedResponse.build(
        items=[ActivityLogResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
