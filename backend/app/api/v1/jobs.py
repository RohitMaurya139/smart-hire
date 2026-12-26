from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.job import (
    JobCreateRequest,
    JobResponse,
    JobStatusUpdateRequest,
    JobUpdateRequest,
)
from app.services.job_service import JobService
from app.services.talent_rediscovery_service import (
    TalentRediscoveryResponse,
    TalentRediscoveryService,
)
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("", response_model=PaginatedResponse[JobResponse])
def list_jobs(
    status_filter: str | None = Query(default=None, alias="status"),
    department: str | None = None,
    work_mode: str | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> PaginatedResponse[JobResponse]:
    return JobService(db).list_jobs(
        org_id=ctx.organization.id,
        status=status_filter,
        department=department,
        work_mode=work_mode,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> JobResponse:
    return JobService(db).create_job(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> JobResponse:
    return JobService(db).get_job(org_id=ctx.organization.id, job_id=job_id)


@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: str,
    payload: JobUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> JobResponse:
    return JobService(db).update_job(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        job_id=job_id,
        payload=payload,
    )


@router.post("/{job_id}/status", response_model=JobResponse)
def update_job_status(
    job_id: str,
    payload: JobStatusUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> JobResponse:
    return JobService(db).update_status(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        job_id=job_id,
        payload=payload,
    )


@router.get("/{job_id}/rediscover-candidates", response_model=TalentRediscoveryResponse)
def rediscover_candidates_for_job(
    job_id: str,
    limit: int = Query(default=10, ge=1, le=50),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> TalentRediscoveryResponse:
    """Surface relevant past candidates already in the org using semantic embeddings."""
    return TalentRediscoveryService(db).rediscover_for_job(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        job_id=job_id,
        limit=limit,
    )


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> Response:
    JobService(db).delete_job(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        job_id=job_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
