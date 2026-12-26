from __future__ import annotations

from typing import Any

from app.core.exceptions import NotFoundError
from app.models.entities import (
    Application,
    Candidate,
    Communication,
    Interview,
    InterviewQuestion,
    MatchingRun,
    Organization,
)
from app.models.enums import CommunicationStatus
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

from ai_engine.workflows.agent_graph import AgentToolbox, run_langgraph_recruiter_agent
from ai_engine.workflows.comm_drafter import draft_communication_with_router
from ai_engine.workflows.interview_prep import generate_interview_pack_with_router
from ai_engine.workflows.job_drafter import draft_job_with_router


class AssistantService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics_repo = AnalyticsRepository(db)
        self.job_repo = JobRepository(db)
        self.app_repo = ApplicationRepository(db)
        self.audit_repo = AuditRepository(db)

    def _build_toolbox(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        router: Any,
    ) -> AgentToolbox:
        """Build strictly tenant-scoped allowlisted tools bound to the verified org_id."""

        def get_pipeline_summary() -> dict[str, Any]:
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
            return {
                "organization_name": org.name if org else "Workspace",
                "active_jobs": counts["active_jobs"],
                "total_jobs": counts["total_jobs"],
                "total_candidates": counts["total_candidates"],
                "total_applications": counts["total_applications"],
                "stage_counts": dict(stage_pairs),
                "upcoming_interviews": upcoming,
                "job_titles": [r[1] for r in top_jobs],
            }

        def search_candidates(query: str, limit: int) -> list[dict[str, Any]]:
            terms = [t.lower() for t in query.split() if t.strip()]
            cands = list(
                self.db.scalars(
                    select(Candidate)
                    .options(selectinload(Candidate.applications).selectinload(Application.job))
                    .where(Candidate.organization_id == org_id)
                    .order_by(Candidate.created_at.desc())
                ).all()
            )
            scored: list[tuple[float, dict[str, Any]]] = []
            for c in cands:
                haystack = " ".join(
                    [
                        c.full_name or "",
                        c.current_title or "",
                        c.location or "",
                        " ".join(c.skills or []),
                    ]
                ).lower()
                if terms and not any(t in haystack for t in terms):
                    continue
                app = c.applications[0] if c.applications else None
                cov: float | None = None
                if app:
                    latest = self.db.scalar(
                        select(MatchingRun)
                        .where(
                            MatchingRun.organization_id == org_id,
                            MatchingRun.application_id == app.id,
                        )
                        .order_by(MatchingRun.created_at.desc())
                    )
                    cov = latest.coverage_percent if latest else None
                scored.append(
                    (
                        cov if cov is not None else -1.0,
                        {
                            "candidate_id": c.id,
                            "candidate_name": c.full_name,
                            "application_id": app.id if app else None,
                            "job_title": app.job.title if (app and app.job) else None,
                            "stage": app.stage if app else None,
                            "coverage_percent": cov,
                        },
                    )
                )
            scored.sort(key=lambda pair: pair[0], reverse=True)
            return [row for _, row in scored[: max(1, min(limit, 5))]]

        def get_matching_evidence(application_id: str) -> dict[str, Any]:
            app = self.app_repo.get_by_id(org_id, application_id)
            if not app:
                return {"application_id": application_id, "evidence_found": 0}
            latest = self.db.scalar(
                select(MatchingRun)
                .options(selectinload(MatchingRun.evidence_items))
                .where(
                    MatchingRun.organization_id == org_id,
                    MatchingRun.application_id == app.id,
                )
                .order_by(MatchingRun.created_at.desc())
            )
            found = verify = missing = 0
            if latest:
                for ev in latest.evidence_items:
                    if ev.evidence_status == "evidence_found":
                        found += 1
                    elif ev.evidence_status == "needs_verification":
                        verify += 1
                    else:
                        missing += 1
            return {
                "application_id": app.id,
                "candidate_name": app.candidate.full_name if app.candidate else "",
                "evidence_found": found,
                "needs_verification": verify,
                "not_found": missing,
            }

        def draft_interview_pack(application_id: str) -> dict[str, Any]:
            app = self.app_repo.get_by_id(org_id, application_id)
            if not app:
                return {"questions_drafted": 0}
            org = self.db.scalar(select(Organization).where(Organization.id == org_id))
            interview = self.db.scalar(
                select(Interview)
                .execution_options(populate_existing=True)
                .options(selectinload(Interview.questions))
                .where(
                    Interview.organization_id == org_id,
                    Interview.application_id == app.id,
                )
                .order_by(Interview.created_at.desc())
            )
            job_title = app.job.title if app.job else "Role"
            if not interview:
                interview = Interview(
                    organization_id=org_id,
                    application_id=app.id,
                    interviewer_id=actor_user_id,
                    round_name="Technical Round 1",
                    interview_type="technical",
                    duration_minutes=45,
                    timezone=org.default_timezone if org else "Asia/Kolkata",
                    invitation_draft=(
                        f"Subject: Interview Invitation — {job_title}\n"
                        "(Agent draft — confirm date/time before sending.)"
                    ),
                )
                self.db.add(interview)
                self.db.flush()
                self.db.commit()
            interview = self.db.scalar(
                select(Interview)
                .execution_options(populate_existing=True)
                .options(selectinload(Interview.questions))
                .where(Interview.id == interview.id)
            )
            if interview and len(interview.questions) == 0:
                job = self.job_repo.get_by_id(org_id, app.job_id)
                req_labels = [r.label for r in job.requirements] if job else []
                pack, _p, _m = generate_interview_pack_with_router(
                    job_title=job_title,
                    requirements=req_labels,
                    verification_gaps=[],
                    difficulty="medium",
                    count=4,
                    router=router,
                )
                for idx, q in enumerate(pack.questions):
                    self.db.add(
                        InterviewQuestion(
                            organization_id=org_id,
                            interview_id=interview.id,
                            category=q.category,
                            difficulty=q.difficulty,
                            question_text=q.question_text,
                            expected_concepts=q.expected_concepts,
                            rubric_guidance=q.rubric_guidance,
                            source_origin="ai_draft",
                            is_approved=False,
                            sort_order=idx,
                        )
                    )
                self.db.commit()
                return {"interview_id": interview.id, "questions_drafted": len(pack.questions)}
            return {
                "interview_id": interview.id if interview else None,
                "questions_drafted": len(interview.questions) if interview else 0,
            }

        def draft_communication(application_id: str, comm_type: str) -> dict[str, Any]:
            app = self.app_repo.get_by_id(org_id, application_id)
            if not app:
                return {"comm_id": None, "status": "skipped"}
            existing = self.db.scalar(
                select(Communication).where(
                    Communication.organization_id == org_id,
                    Communication.application_id == app.id,
                    Communication.comm_type == comm_type,
                )
            )
            if existing:
                return {"comm_id": existing.id, "status": existing.status}
            org = self.db.scalar(select(Organization).where(Organization.id == org_id))
            draft, _p, _m = draft_communication_with_router(
                comm_type=comm_type,
                candidate_name=app.candidate.full_name if app.candidate else "Candidate",
                job_title=app.job.title if app.job else "Open Role",
                organization_name=org.name if org else "SmartHire",
                stage=app.stage,
                router=router,
            )
            comm = Communication(
                organization_id=org_id,
                application_id=app.id,
                author_id=actor_user_id,
                comm_type=comm_type,
                recipient_email=app.candidate.email if app.candidate else "",
                subject=draft.subject.strip(),
                body_draft=draft.body_draft.strip(),
                status=CommunicationStatus.DRAFT.value,
                source_origin="ai_draft",
                placeholders_to_verify=list(draft.placeholders_to_verify),
            )
            self.db.add(comm)
            self.db.commit()
            return {"comm_id": comm.id, "status": comm.status}

        return AgentToolbox(
            get_pipeline_summary=get_pipeline_summary,
            search_candidates=search_candidates,
            get_matching_evidence=get_matching_evidence,
            draft_interview_pack=draft_interview_pack,
            draft_communication=draft_communication,
        )

    def chat(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        message: str,
    ) -> AssistantChatResponse:
        require_role(actor_role, RECRUITING_ROLES)
        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        toolbox = self._build_toolbox(
            org_id=org_id,
            actor_user_id=actor_user_id,
            router=router,
        )
        res = run_langgraph_recruiter_agent(
            message=message,
            toolbox=toolbox,
            router=router,
        )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="assistant",
            entity_id=org_id,
            action="assistant_query_executed",
            metadata={
                "tools_used": res.tools_used,
                "steps_count": len(res.agent_steps),
                "provider": res.provider,
                "graph_engine": res.graph_engine,
                "requires_confirmation": res.requires_confirmation,
            },
        )
        self.db.commit()
        return AssistantChatResponse(
            reply=res.reply,
            tools_used=res.tools_used,
            agent_steps=res.agent_steps,
            graph_engine=res.graph_engine,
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
