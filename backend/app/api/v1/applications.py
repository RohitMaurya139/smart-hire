from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.application import (
    ApplicationCreateRequest,
    ApplicationNotesUpdateRequest,
    ApplicationResponse,
    ApplicationStageUpdateRequest,
)
from app.schemas.common import PaginatedResponse
from app.services.application_service import ApplicationService
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.get("", response_model=PaginatedResponse[ApplicationResponse])
def list_applications(
    job_id: str | None = None,
    candidate_id: str | None = None,
    stage: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ApplicationResponse]:
    return ApplicationService(db).list_applications(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        job_id=job_id,
        candidate_id=candidate_id,
        stage=stage,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    return ApplicationService(db).create_application(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.patch("/{app_id}/stage", response_model=ApplicationResponse)
def update_application_stage(
    app_id: str,
    payload: ApplicationStageUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    return ApplicationService(db).update_stage(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        app_id=app_id,
        payload=payload,
    )


@router.patch("/{app_id}/notes", response_model=ApplicationResponse)
def update_application_notes(
    app_id: str,
    payload: ApplicationNotesUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ApplicationResponse:
    return ApplicationService(db).update_notes(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        app_id=app_id,
        payload=payload,
    )
