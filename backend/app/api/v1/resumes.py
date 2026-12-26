from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.resume import BulkUploadResponse, ParsedProfileResponse, ResumeFileResponse
from app.services.bulk_triage_service import BulkTriageService
from app.services.resume_service import ResumeService
from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/resumes", tags=["Resume Intelligence"])


@router.get("", response_model=list[ResumeFileResponse])
def list_resumes(
    candidate_id: str | None = None,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[ResumeFileResponse]:
    return ResumeService(db).list_resumes(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        candidate_id=candidate_id,
    )


@router.post("/upload", response_model=ResumeFileResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    candidate_id: str | None = Form(default=None),
    auto_parse: bool = Form(default=True),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ResumeFileResponse:
    content = await file.read()
    return ResumeService(db).upload_resume(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        candidate_id=candidate_id or None,
        filename=file.filename or "resume.pdf",
        content_type=file.content_type,
        content=content,
        auto_parse=auto_parse,
    )


@router.post("/bulk-upload", response_model=BulkUploadResponse, status_code=status.HTTP_201_CREATED)
async def bulk_upload_resumes(
    job_id: str = Form(...),
    files: list[UploadFile] = File(...),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> BulkUploadResponse:
    """Batch upload PDF/DOCX resumes, auto-parse, match, and return evidence-sorted triage."""
    payload: list[tuple[str, str | None, bytes]] = []
    for upload in files:
        payload.append(
            (upload.filename or "resume.pdf", upload.content_type, await upload.read())
        )
    return BulkTriageService(db).process_bulk_upload(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        job_id=job_id,
        files=payload,
    )


@router.get("/{resume_id}", response_model=ParsedProfileResponse)
def get_resume_detail(
    resume_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ParsedProfileResponse:
    return ResumeService(db).get_resume_detail(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        resume_id=resume_id,
    )


@router.post("/{resume_id}/parse", response_model=ParsedProfileResponse)
def parse_resume(
    resume_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> ParsedProfileResponse:
    return ResumeService(db).parse_resume(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        resume_id=resume_id,
    )


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> Response:
    ResumeService(db).delete_resume(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        resume_id=resume_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
