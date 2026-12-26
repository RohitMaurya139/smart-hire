from __future__ import annotations

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.entities import MatchingEvidence, MatchingRun, ResumeFile
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.schemas.resume import MatchingRunResponse
from app.services.ai_service import create_ai_router
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ai_engine.workflows.matcher import RequirementSpec, evaluate_match_with_router


class MatchingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def run_for_application(
        self,
        *,
        org_id: str,
        actor_user_id: str | None,
        actor_role: str | None,
        application_id: str,
        skip_role_check: bool = False,
    ) -> MatchingRunResponse:
        if not skip_role_check:
            require_role(actor_role or "", RECRUITING_ROLES)
        application = self.app_repo.get_by_id(org_id, application_id)
        if not application:
            raise NotFoundError("Application not found.")

        job = self.job_repo.get_by_id(org_id, application.job_id)
        if not job:
            raise NotFoundError("Job not found.")
        if not job.requirements:
            raise BadRequestError(
                "Add at least one structured requirement to this job before running matching.",
                code="NO_JOB_REQUIREMENTS",
            )

        # Fetch latest extracted resume text (if uploaded)
        latest_resume = self.db.scalar(
            select(ResumeFile)
            .where(
                ResumeFile.organization_id == org_id,
                ResumeFile.candidate_id == application.candidate_id,
            )
            .order_by(ResumeFile.created_at.desc())
        )
        resume_text = (
            latest_resume.extracted_text if (latest_resume and latest_resume.extracted_text) else ""
        )
        candidate_skills = list(application.candidate.skills or [])

        req_specs = [
            RequirementSpec(
                requirement_id=r.id,
                label=r.label,
                description=r.description,
                importance=r.importance,
                weight=r.weight,
            )
            for r in job.requirements
        ]
        req_lookup = {r.label.strip().lower(): r for r in req_specs}

        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        eval_out, coverage, provider, model, prompt_version = evaluate_match_with_router(
            job_title=job.title,
            requirements=req_specs,
            candidate_skills=candidate_skills,
            resume_text=resume_text,
            router=router,
        )

        criteria_snapshot = [
            {
                "requirement_id": r.requirement_id,
                "label": r.label,
                "importance": r.importance,
                "weight": r.weight,
            }
            for r in req_specs
        ]
        run = MatchingRun(
            organization_id=org_id,
            application_id=application.id,
            job_id=job.id,
            candidate_id=application.candidate_id,
            ai_provider=provider,
            ai_model=model,
            status="completed",
            coverage_percent=coverage,
            criteria_snapshot=criteria_snapshot,
            summary=eval_out.summary,
            uncertainty_notes=eval_out.uncertainty_notes,
            prompt_version=prompt_version,
        )
        self.db.add(run)
        self.db.flush()

        for item in eval_out.items:
            matched_req = req_lookup.get(item.requirement_label.strip().lower())
            self.db.add(
                MatchingEvidence(
                    organization_id=org_id,
                    matching_run_id=run.id,
                    job_requirement_id=matched_req.requirement_id if matched_req else None,
                    requirement_label=item.requirement_label[:180],
                    importance=matched_req.importance if matched_req else "required",
                    weight=matched_req.weight if matched_req else 5,
                    evidence_status=item.evidence_status,
                    evidence_excerpt=item.evidence_excerpt,
                    source_reference=item.source_reference,
                    confidence=item.confidence,
                    explanation=item.explanation,
                )
            )

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="matching_run",
            entity_id=run.id,
            action="matching_run_completed",
            metadata={
                "application_id": application.id,
                "provider": provider,
                "model": model,
                "coverage_percent": coverage,
            },
        )
        self.db.commit()
        loaded = self.db.scalar(
            select(MatchingRun)
            .options(selectinload(MatchingRun.evidence_items))
            .where(MatchingRun.id == run.id)
        )
        assert loaded is not None
        return MatchingRunResponse.model_validate(loaded)

    def list_for_application(
        self,
        *,
        org_id: str,
        actor_role: str,
        application_id: str,
    ) -> list[MatchingRunResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        application = self.app_repo.get_by_id(org_id, application_id)
        if not application:
            raise NotFoundError("Application not found.")
        runs = list(
            self.db.scalars(
                select(MatchingRun)
                .options(selectinload(MatchingRun.evidence_items))
                .where(
                    MatchingRun.organization_id == org_id,
                    MatchingRun.application_id == application_id,
                )
                .order_by(MatchingRun.created_at.desc())
            ).all()
        )
        return [MatchingRunResponse.model_validate(r) for r in runs]
