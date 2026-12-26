from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.resume import MatchingRunResponse
from app.services.matching_service import MatchingService
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/matching", tags=["Explainable Matching"])


@router.post(
    "/applications/{application_id}/run",
    response_model=MatchingRunResponse,
    status_code=status.HTTP_201_CREATED,
)
def run_matching_for_application(
    application_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> MatchingRunResponse:
    return MatchingService(db).run_for_application(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        application_id=application_id,
    )


@router.get("/applications/{application_id}", response_model=list[MatchingRunResponse])
def list_matching_runs(
    application_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[MatchingRunResponse]:
    return MatchingService(db).list_for_application(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        application_id=application_id,
    )
