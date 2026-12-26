from __future__ import annotations

from app.core.exceptions import AppError, BadRequestError, NotFoundError
from app.models.entities import Application, Candidate, MatchingRun
from app.models.enums import ApplicationStage
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.schemas.resume import BulkResumeItemResult, BulkUploadResponse
from app.services.autopilot_service import AutopilotService
from app.services.matching_service import MatchingService
from app.services.resume_service import ResumeService
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

MAX_BULK_FILES = 50


class BulkTriageService:
    """Batch resume intake, parse, match, and evidence-sorted triage helper."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.job_repo = JobRepository(db)
        self.resume_service = ResumeService(db)
        self.matching_service = MatchingService(db)
        self.autopilot = AutopilotService(db)
        self.audit_repo = AuditRepository(db)

    def process_bulk_upload(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        job_id: str,
        files: list[tuple[str, str | None, bytes]],
    ) -> BulkUploadResponse:
        require_role(actor_role, RECRUITING_ROLES)
        if not files:
            raise BadRequestError("Upload at least one PDF or DOCX file.", code="EMPTY_BATCH")
        if len(files) > MAX_BULK_FILES:
            raise BadRequestError(
                f"Maximum {MAX_BULK_FILES} resumes allowed per bulk batch.",
                code="BATCH_TOO_LARGE",
            )

        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Target job not found.")
        job_title = job.title
        has_requirements = bool(job.requirements)

        results: list[BulkResumeItemResult] = []
        succeeded = 0
        needs_review = 0
        failed = 0

        for filename, content_type, content in files:
            try:
                stored = self.resume_service.upload_resume(
                    org_id=org_id,
                    actor_user_id=actor_user_id,
                    actor_role=actor_role,
                    candidate_id=None,
                    filename=filename,
                    content_type=content_type,
                    content=content,
                    auto_parse=True,
                )

                cand = self.db.scalar(
                    select(Candidate).where(
                        Candidate.organization_id == org_id,
                        Candidate.id == stored.candidate_id,
                    )
                )
                app = Application(
                    organization_id=org_id,
                    job_id=job_id,
                    candidate_id=stored.candidate_id,
                    stage=ApplicationStage.APPLIED.value,
                    source="bulk_upload",
                    stage_updated_by_id=actor_user_id,
                )
                self.db.add(app)
                self.db.commit()

                # Trigger Autopilot (auto-match + confirmation draft if enabled)
                self.autopilot.on_application_received(
                    org_id=org_id,
                    application_id=app.id,
                    actor_user_id=actor_user_id,
                )

                # Always run matching for bulk triage if job has requirements and none ran yet
                latest_match = self.db.scalar(
                    select(MatchingRun)
                    .options(selectinload(MatchingRun.evidence_items))
                    .where(
                        MatchingRun.organization_id == org_id,
                        MatchingRun.application_id == app.id,
                    )
                    .order_by(MatchingRun.created_at.desc())
                )
                if has_requirements and not latest_match:
                    self.matching_service.run_for_application(
                        org_id=org_id,
                        actor_user_id=actor_user_id,
                        actor_role=actor_role,
                        application_id=app.id,
                    )
                    latest_match = self.db.scalar(
                        select(MatchingRun)
                        .options(selectinload(MatchingRun.evidence_items))
                        .where(
                            MatchingRun.organization_id == org_id,
                            MatchingRun.application_id == app.id,
                        )
                        .order_by(MatchingRun.created_at.desc())
                    )

                ev_found = 0
                ev_verify = 0
                ev_missing = 0
                cov: float | None = None
                if latest_match:
                    cov = latest_match.coverage_percent
                    for item in latest_match.evidence_items:
                        if item.evidence_status == "evidence_found":
                            ev_found += 1
                        elif item.evidence_status == "needs_verification":
                            ev_verify += 1
                        else:
                            ev_missing += 1

                if stored.processing_status == "needs_review":
                    needs_review += 1
                    item_status = "needs_review"
                else:
                    succeeded += 1
                    item_status = "completed"

                results.append(
                    BulkResumeItemResult(
                        filename=filename,
                        status=item_status,
                        resume_id=stored.id,
                        candidate_id=stored.candidate_id,
                        candidate_name=cand.full_name if cand else filename,
                        application_id=app.id,
                        stage=app.stage,
                        coverage_percent=cov,
                        evidence_found=ev_found,
                        needs_verification=ev_verify,
                        not_found=ev_missing,
                        skills_count=int(stored.parser_metadata.get("skills_count", 0)),
                    )
                )
            except AppError as exc:
                self.db.rollback()
                failed += 1
                detail = exc.detail.get("detail", str(exc.detail)) if isinstance(
                    exc.detail, dict
                ) else str(exc.detail)
                results.append(
                    BulkResumeItemResult(
                        filename=filename,
                        status="failed",
                        error=str(detail)[:300],
                    )
                )
            except Exception as exc:
                self.db.rollback()
                failed += 1
                results.append(
                    BulkResumeItemResult(
                        filename=filename,
                        status="failed",
                        error=f"Processing error ({type(exc).__name__}).",
                    )
                )

        # Sort evidence-first: highest coverage_percent first, failed/None at bottom
        results.sort(
            key=lambda r: (
                0 if r.status != "failed" else 1,
                -(r.coverage_percent if r.coverage_percent is not None else -1.0),
            )
        )

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="resume_file",
            entity_id=job_id,
            action="resumes_bulk_uploaded",
            metadata={
                "total_files": len(files),
                "succeeded": succeeded,
                "needs_review": needs_review,
                "failed": failed,
            },
        )
        self.db.commit()

        return BulkUploadResponse(
            job_id=job_id,
            job_title=job_title,
            total_files=len(files),
            succeeded=succeeded,
            needs_review=needs_review,
            failed=failed,
            items=results,
        )
