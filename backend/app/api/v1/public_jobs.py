from __future__ import annotations

from app.db.session import get_db
from app.schemas.common import PaginatedResponse
from app.schemas.job import PublicJobResponse
from app.schemas.resume import PublicApplyResponse
from app.services.job_service import JobService
from app.services.resume_service import ResumeService
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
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


@router.post(
    "/{job_id}/apply",
    response_model=PublicApplyResponse,
    status_code=status.HTTP_201_CREATED,
)
async def apply_to_public_job(
    job_id: str,
    full_name: str = Form(..., min_length=2, max_length=180),
    email: str = Form(...),
    phone: str | None = Form(default=None),
    location: str | None = Form(default=None),
    cover_note: str | None = Form(default=None),
    consent_given: bool = Form(...),
    resume: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> PublicApplyResponse:
    content = await resume.read()
    app_id, cand_id, stored, autopilot_actions = ResumeService(db).public_apply_to_job(
        job_id=job_id,
        full_name=full_name,
        email=email,
        phone=phone,
        location=location,
        cover_note=cover_note,
        consent_given=consent_given,
        filename=resume.filename or "resume.pdf",
        content_type=resume.content_type,
        content=content,
    )
    return PublicApplyResponse(
        application_id=app_id,
        candidate_id=cand_id,
        resume_id=stored.id,
        processing_status=stored.processing_status,
        message="Application received successfully. Thank you for applying!",
        # Keep internal match coverage private from public applicants
        autopilot_actions=[a for a in autopilot_actions if "coverage" not in a.lower()],
    )
