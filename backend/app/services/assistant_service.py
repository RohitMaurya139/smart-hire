from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.models.entities import Interview, MatchingRun, Organization
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.analytics_repo import AnalyticsRepository
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.schemas.phase3 import (
    AssistantChatResponse,
    CandidateCompareRow,
    DraftJobRequest,
    DraftJobResponse,
)
from app.services.ai_service import create_ai_router
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from ai_engine.workflows.job_drafter import draft_job_with_router
from ai_engine.workflows.recruiter_assistant import (
    AssistantContextSnapshot,
    run_recruiter_assistant,
)


class AssistantService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics_repo = AnalyticsRepository(db)
        self.job_repo = JobRepository(db)
        self.app_repo = ApplicationRepository(db)
        self.audit_repo = AuditRepository(db)

    def chat(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        message: str,
    ) -> AssistantChatResponse:
        require_role(actor_role, RECRUITING_ROLES)
        org = self.db.scalar(select(Organization).where(Organization.id == org_id))
        counts = self.analytics_repo.get_overview_counts(org_id)
        stage_pairs = self.analytics_repo.get_stage_breakdown(org_id)
        top_jobs = self.analytics_repo.get_top_jobs(org_id, limit=5)
        upcoming = (
            self.db.scalar(
                select(func.count())
                .select_from(Interview)
                .where(Interview.organization_id == org_id, Interview.status == "scheduled")
            )
            or 0
        )

        snapshot = AssistantContextSnapshot(
            organization_name=org.name if org else "Workspace",
            active_jobs=counts["active_jobs"],
            total_jobs=counts["total_jobs"],
            total_candidates=counts["total_candidates"],
            total_applications=counts["total_applications"],
            stage_counts=dict(stage_pairs),
            upcoming_interviews=upcoming,
            job_titles=[r[1] for r in top_jobs],
        )

        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        res = run_recruiter_assistant(message=message, snapshot=snapshot, router=router)
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="assistant",
            entity_id=org_id,
            action="assistant_query_executed",
            metadata={
                "tools_used": res.tools_used,
                "provider": res.provider,
                "requires_confirmation": res.requires_confirmation,
            },
        )
        self.db.commit()
        return AssistantChatResponse(
            reply=res.reply,
            tools_used=res.tools_used,
            provider=res.provider,
            model=res.model,
            requires_confirmation=res.requires_confirmation,
            pending_action=res.pending_action,
        )

    def draft_job(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: DraftJobRequest,
    ) -> DraftJobResponse:
        require_role(actor_role, RECRUITING_ROLES)
        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        draft, provider, model = draft_job_with_router(
            title=payload.title,
            notes=payload.notes,
            skills_hint=payload.skills_hint,
            router=router,
        )
        return DraftJobResponse(
            title=draft.title,
            description=draft.description,
            responsibilities=draft.responsibilities,
            qualifications=draft.qualifications,
            requirements=[r.model_dump() for r in draft.requirements],
            inclusive_language_notes=draft.inclusive_language_notes,
            provider=provider,
            model=model,
        )

    def compare_candidates(
        self,
        *,
        org_id: str,
        actor_role: str,
        job_id: str,
    ) -> list[CandidateCompareRow]:
        require_role(actor_role, RECRUITING_ROLES)
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")
        apps, _ = self.app_repo.list_for_org(org_id, job_id=job_id, page=1, page_size=50)
        rows: list[CandidateCompareRow] = []
        for app in apps:
            latest = self.db.scalar(
                select(MatchingRun)
                .options(selectinload(MatchingRun.evidence_items))
                .where(
                    MatchingRun.organization_id == org_id,
                    MatchingRun.application_id == app.id,
                )
                .order_by(MatchingRun.created_at.desc())
            )
            ev_summary = (
                {e.requirement_label: e.evidence_status for e in latest.evidence_items}
                if latest
                else {}
            )
            rows.append(
                CandidateCompareRow(
                    application_id=app.id,
                    candidate_id=app.candidate_id,
                    candidate_name=app.candidate.full_name if app.candidate else "",
                    stage=app.stage,
                    coverage_percent=latest.coverage_percent if latest else None,
                    evidence_summary=ev_summary,
                )
            )
        return rows
