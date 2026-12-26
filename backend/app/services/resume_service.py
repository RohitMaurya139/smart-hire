from __future__ import annotations

from app.core.exceptions import BadRequestError, NotFoundError
from app.db.base import utc_now
from app.models.entities import (
    Application,
    Candidate,
    CandidateEducation,
    CandidateExperience,
    CandidateSkill,
    ResumeFile,
)
from app.models.enums import ApplicationStage, ResumeProcessingStatus
from app.permissions.roles import ADMIN_ROLES, RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.job_repo import JobRepository
from app.schemas.resume import (
    CandidateEducationItem,
    CandidateExperienceItem,
    CandidateSkillItem,
    ParsedProfileResponse,
    ResumeFileResponse,
)
from app.services.ai_service import create_ai_router
from app.services.storage_service import (
    get_storage_backend,
    sanitize_filename,
    validate_resume_upload,
)
from app.services.text_extractor import extract_resume_text
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_engine import AIProviderError
from ai_engine.workflows.resume_parser import parse_resume_with_router


class ResumeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.storage = get_storage_backend()
        self.cand_repo = CandidateRepository(db)
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def _get_resume_or_404(self, org_id: str, resume_id: str) -> ResumeFile:
        resume = self.db.scalar(
            select(ResumeFile).where(
                ResumeFile.organization_id == org_id,
                ResumeFile.id == resume_id,
            )
        )
        if not resume:
            raise NotFoundError("Resume file not found.")
        return resume

    def list_resumes(
        self,
        *,
        org_id: str,
        actor_role: str,
        candidate_id: str | None = None,
    ) -> list[ResumeFileResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        stmt = select(ResumeFile).where(ResumeFile.organization_id == org_id)
        if candidate_id:
            stmt = stmt.where(ResumeFile.candidate_id == candidate_id)
        items = list(self.db.scalars(stmt.order_by(ResumeFile.created_at.desc())).all())
        return [ResumeFileResponse.model_validate(r) for r in items]

    def get_resume_detail(
        self,
        *,
        org_id: str,
        actor_role: str,
        resume_id: str,
    ) -> ParsedProfileResponse:
        require_role(actor_role, RECRUITING_ROLES)
        resume = self._get_resume_or_404(org_id, resume_id)
        candidate = self.cand_repo.get_by_id(org_id, resume.candidate_id)
        skills = list(
            self.db.scalars(
                select(CandidateSkill).where(
                    CandidateSkill.organization_id == org_id,
                    CandidateSkill.candidate_id == resume.candidate_id,
                )
            ).all()
        )
        exps = list(
            self.db.scalars(
                select(CandidateExperience).where(
                    CandidateExperience.organization_id == org_id,
                    CandidateExperience.candidate_id == resume.candidate_id,
                )
            ).all()
        )
        edus = list(
            self.db.scalars(
                select(CandidateEducation).where(
                    CandidateEducation.organization_id == org_id,
                    CandidateEducation.candidate_id == resume.candidate_id,
                )
            ).all()
        )
        return ParsedProfileResponse(
            resume=ResumeFileResponse.model_validate(resume),
            skills=[CandidateSkillItem.model_validate(s) for s in skills],
            experiences=[CandidateExperienceItem.model_validate(e) for e in exps],
            education=[CandidateEducationItem.model_validate(e) for e in edus],
            ai_extracted_snapshot=candidate.ai_extracted_snapshot if candidate else None,
        )

    def upload_resume(
        self,
        *,
        org_id: str,
        actor_user_id: str | None,
        actor_role: str | None,
        candidate_id: str | None,
        filename: str,
        content_type: str | None,
        content: bytes,
        auto_parse: bool = True,
        consent_given: bool = False,
    ) -> ResumeFileResponse:
        if actor_role is not None:
            require_role(actor_role, RECRUITING_ROLES)

        ext, mime, sha256 = validate_resume_upload(
            filename=filename,
            content_type=content_type,
            content=content,
        )
        extraction = extract_resume_text(content=content, extension=ext)
        safe_name = sanitize_filename(filename)

        candidate: Candidate | None = None
        if candidate_id:
            candidate = self.cand_repo.get_by_id(org_id, candidate_id)
            if not candidate:
                raise NotFoundError("Candidate not found in this workspace.")
        else:
            # Create placeholder candidate to hold parsed fields cleanly
            candidate = Candidate(
                organization_id=org_id,
                full_name=safe_name.rsplit(".", 1)[0][:160] or "Uploaded Candidate",
                email=f"pending-{sha256[:10]}@example.com",
                source="resume_upload",
                consent_given=consent_given,
                consent_at=utc_now() if consent_given else None,
                consent_version="v1" if consent_given else None,
            )
            self.db.add(candidate)
            self.db.flush()

        storage_key = self.storage.save(organization_id=org_id, extension=ext, content=content)
        status_val = (
            ResumeProcessingStatus.UPLOADED.value
            if extraction.text
            else ResumeProcessingStatus.NEEDS_REVIEW.value
        )
        resume = ResumeFile(
            organization_id=org_id,
            candidate_id=candidate.id,
            uploaded_by_id=actor_user_id,
            storage_key=storage_key,
            original_filename=safe_name,
            mime_type=mime,
            file_size_bytes=len(content),
            sha256_hash=sha256,
            extracted_text=extraction.text,
            processing_status=status_val,
            parser_metadata={
                "format": extraction.format,
                "page_count": extraction.page_count,
                "warnings": extraction.warnings,
            },
        )
        self.db.add(resume)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="resume_file",
            entity_id=resume.id,
            action="resume_uploaded",
            metadata={"format": ext, "size_bytes": len(content)},
        )
        self.db.commit()
        self.db.refresh(resume)

        if auto_parse and extraction.text:
            self._parse_resume_internal(
                org_id=org_id,
                actor_user_id=actor_user_id,
                resume=resume,
                candidate=candidate,
            )
            self.db.refresh(resume)
        return ResumeFileResponse.model_validate(resume)

    def parse_resume(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        resume_id: str,
    ) -> ParsedProfileResponse:
        require_role(actor_role, RECRUITING_ROLES)
        resume = self._get_resume_or_404(org_id, resume_id)
        candidate = self.cand_repo.get_by_id(org_id, resume.candidate_id)
        if not candidate:
            raise NotFoundError("Candidate not found.")
        if not resume.extracted_text:
            raise BadRequestError(
                "No readable text was extracted from this file. Please review manually.",
                code="NO_EXTRACTED_TEXT",
            )
        self._parse_resume_internal(
            org_id=org_id,
            actor_user_id=actor_user_id,
            resume=resume,
            candidate=candidate,
        )
        return self.get_resume_detail(org_id=org_id, actor_role=actor_role, resume_id=resume.id)

    def _parse_resume_internal(
        self,
        *,
        org_id: str,
        actor_user_id: str | None,
        resume: ResumeFile,
        candidate: Candidate,
    ) -> None:
        resume.processing_status = ResumeProcessingStatus.PROCESSING.value
        resume.processing_error = None
        self.db.commit()

        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        try:
            parsed, provider_used, model_used, prompt_version = parse_resume_with_router(
                resume_text=resume.extracted_text or "",
                router=router,
            )
        except AIProviderError as exc:
            resume.processing_status = ResumeProcessingStatus.FAILED.value
            resume.processing_error = str(exc)[:480]
            self.db.commit()
            return

        # Keep immutable original AI extraction snapshot separate from human edits
        candidate.ai_extracted_snapshot = parsed.model_dump()
        if not candidate.manually_edited:
            if parsed.full_name and candidate.source == "resume_upload":
                candidate.full_name = parsed.full_name[:180]
            if parsed.email and candidate.email.startswith("pending-"):
                candidate.email = parsed.email
            if parsed.phone and not candidate.phone:
                candidate.phone = parsed.phone[:40]
            if parsed.location and not candidate.location:
                candidate.location = parsed.location[:140]
            if parsed.current_title and not candidate.current_title:
                candidate.current_title = parsed.current_title[:160]
            if parsed.total_experience_years is not None:
                candidate.total_experience_years = parsed.total_experience_years
            if parsed.summary and not candidate.summary:
                candidate.summary = parsed.summary
            if parsed.skills:
                existing_lower = {s.lower() for s in (candidate.skills or [])}
                merged = list(candidate.skills or [])
                for sk in parsed.skills:
                    if sk.skill_name.lower() not in existing_lower:
                        existing_lower.add(sk.skill_name.lower())
                        merged.append(sk.skill_name)
                candidate.skills = merged

        # Replace previous AI-extracted child records while preserving any human-authored ones
        for model_cls in (CandidateSkill, CandidateExperience, CandidateEducation):
            old_rows = self.db.scalars(
                select(model_cls).where(
                    model_cls.organization_id == org_id,
                    model_cls.candidate_id == candidate.id,
                    model_cls.source_origin == "ai_extracted",
                )
            ).all()
            for row in old_rows:
                self.db.delete(row)

        for sk in parsed.skills:
            self.db.add(
                CandidateSkill(
                    organization_id=org_id,
                    candidate_id=candidate.id,
                    skill_name=sk.skill_name[:140],
                    source_origin="ai_extracted",
                    evidence_excerpt=sk.evidence_excerpt,
                    confidence=sk.confidence,
                )
            )
        for exp in parsed.experiences:
            self.db.add(
                CandidateExperience(
                    organization_id=org_id,
                    candidate_id=candidate.id,
                    company=exp.company[:180],
                    title=exp.title[:180],
                    start_date=exp.start_date,
                    end_date=exp.end_date,
                    is_current=exp.is_current,
                    description=exp.description,
                    source_origin="ai_extracted",
                    evidence_excerpt=exp.evidence_excerpt,
                )
            )
        for edu in parsed.education:
            self.db.add(
                CandidateEducation(
                    organization_id=org_id,
                    candidate_id=candidate.id,
                    institution=edu.institution[:200],
                    degree=edu.degree,
                    field_of_study=edu.field_of_study,
                    graduation_year=edu.graduation_year,
                    source_origin="ai_extracted",
                    evidence_excerpt=edu.evidence_excerpt,
                )
            )

        meta = dict(resume.parser_metadata or {})
        meta.update(
            {
                "provider": provider_used,
                "model": model_used,
                "prompt_version": prompt_version,
                "uncertain_fields": parsed.uncertain_fields,
                "skills_count": len(parsed.skills),
            }
        )
        resume.parser_metadata = meta
        resume.processed_at = utc_now()
        resume.processing_status = (
            ResumeProcessingStatus.NEEDS_REVIEW.value
            if parsed.uncertain_fields
            else ResumeProcessingStatus.COMPLETED.value
        )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="resume_file",
            entity_id=resume.id,
            action="resume_parsed",
            metadata={
                "provider": provider_used,
                "model": model_used,
                "status": resume.processing_status,
            },
        )
        self.db.commit()

    def delete_resume(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        resume_id: str,
    ) -> None:
        require_role(actor_role, ADMIN_ROLES)
        resume = self._get_resume_or_404(org_id, resume_id)
        self.storage.delete(resume.storage_key)
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="resume_file",
            entity_id=resume.id,
            action="resume_deleted",
            metadata={},
        )
        self.db.delete(resume)
        self.db.commit()

    def public_apply_to_job(
        self,
        *,
        job_id: str,
        full_name: str,
        email: str,
        phone: str | None,
        location: str | None,
        cover_note: str | None,
        consent_given: bool,
        filename: str,
        content_type: str | None,
        content: bytes,
    ) -> tuple[str, str, ResumeFileResponse, list[str]]:
        if not consent_given:
            raise BadRequestError(
                "You must provide consent before submitting your application and resume.",
                code="CONSENT_REQUIRED",
            )
        row = self.job_repo.get_public_job_by_id(job_id)
        if not row:
            raise NotFoundError("Published job not found.")
        job, _org_name = row

        normalized_email = email.strip().lower()
        # Do NOT auto-merge silently across applications if different details exist;
        # scope strictly inside the job's owning organization.
        candidate = Candidate(
            organization_id=job.organization_id,
            full_name=full_name.strip()[:180],
            email=normalized_email,
            phone=phone.strip()[:40] if phone else None,
            location=location.strip()[:140] if location else None,
            source="public_application",
            consent_given=True,
            consent_at=utc_now(),
            consent_version="v1",
        )
        self.db.add(candidate)
        self.db.flush()

        app = Application(
            organization_id=job.organization_id,
            job_id=job.id,
            candidate_id=candidate.id,
            stage=ApplicationStage.APPLIED.value,
            source="public_job_board",
            cover_note=cover_note.strip()[:4000] if cover_note else None,
        )
        self.db.add(app)
        self.db.commit()

        resume = self.upload_resume(
            org_id=job.organization_id,
            actor_user_id=None,
            actor_role=None,
            candidate_id=candidate.id,
            filename=filename,
            content_type=content_type,
            content=content,
            auto_parse=True,
            consent_given=True,
        )
        from app.services.autopilot_service import AutopilotService

        autopilot_actions = AutopilotService(self.db).on_application_received(
            org_id=job.organization_id,
            application_id=app.id,
            actor_user_id=None,
        )
        return app.id, candidate.id, resume, autopilot_actions
