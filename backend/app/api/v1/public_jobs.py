from __future__ import annotations

from app.db.session import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.job import PublicJobResponse
from app.services.job_service import JobService
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

router = APIRouter(prefix="/public/jobs", tags=["Public Jobs"])


@router.get("", response_model=PaginatedResponse[PublicJobResponse])
def list_public_jobs(
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PaginatedResponse[PublicJobResponse]:
    return JobService(db).list_public_jobs(search=search, page=page, page_size=page_size)


@router.get("/{job_id}", response_model=PublicJobResponse)
def get_public_job(job_id: str, db: Session = Depends(get_db)) -> PublicJobResponse:
    return JobService(db).get_public_job(job_id)
