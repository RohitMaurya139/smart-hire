from __future__ import annotations

import logging

from app.models.entities import (
    Application,
    Communication,
    Interview,
    InterviewQuestion,
    MatchingRun,
    OnboardingRecord,
    Organization,
)
from app.models.enums import CommunicationStatus, OnboardingStatus
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.services.ai_service import create_ai_router
from app.services.matching_service import MatchingService
from app.services.onboarding_service import DEFAULT_CHECKLIST
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ai_engine.workflows.comm_drafter import draft_communication_with_router
from ai_engine.workflows.interview_prep import generate_interview_pack_with_router

logger = logging.getLogger("smarthire.autopilot")


class AutopilotService:
    """Event-driven preparation pipeline that automates repetitive recruitment setup.

    Responsible AI invariants:
    - Never autonomously hires, rejects, hides, or messages candidates.
    - Every AI question starts `is_approved=False`.
    - Every communication starts `status='draft'` (human approval required before send/copy).
    - Every step is idempotent and isolated so a partial AI failure never breaks the main action.
    """

    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def _is_enabled(self, org_id: str) -> tuple[bool, Organization | None]:
        org = self.db.scalar(select(Organization).where(Organization.id == org_id))
        if not org:
            return False, None
        return bool(org.autopilot_enabled), org

    def _queue_comm_draft(
        self,
        *,
        org: Organization,
        app: Application,
        comm_type: str,
        actor_user_id: str | None,
        interview_context: str | None = None,
        tone: str = "professional",
    ) -> bool:
        existing = self.db.scalar(
            select(Communication).where(
                Communication.organization_id == org.id,
                Communication.application_id == app.id,
                Communication.comm_type == comm_type,
            )
        )
        if existing:
            return False

        router = create_ai_router(
            db=self.db,
            organization_id=org.id,
            triggered_by_id=actor_user_id,
        )
        draft, provider, model = draft_communication_with_router(
            comm_type=comm_type,
            candidate_name=app.candidate.full_name if app.candidate else "Candidate",
            job_title=app.job.title if app.job else "Open Role",
            organization_name=org.name,
            stage=app.stage,
            tone=tone,
            interview_context=interview_context,
            router=router,
        )
        comm = Communication(
            organization_id=org.id,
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
        self.db.flush()
        self.audit_repo.log(
            organization_id=org.id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action="autopilot_comm_drafted",
            metadata={"comm_type": comm_type, "provider": provider, "model": model},
        )
        self.db.commit()
        return True

    def on_application_received(
        self,
        *,
        org_id: str,
        application_id: str,
        actor_user_id: str | None = None,
    ) -> list[str]:
        """Auto-match against job requirements and queue confirmation draft on new application."""
        enabled, org = self._is_enabled(org_id)
        if not enabled or org is None:
            return []

        actions: list[str] = []
        app = self.app_repo.get_by_id(org_id, application_id)
        if not app:
            return []

        # 1. Auto-run explainable matching when job has structured requirements
        try:
            job = self.job_repo.get_by_id(org_id, app.job_id)
            existing_match = self.db.scalar(
                select(MatchingRun).where(
                    MatchingRun.organization_id == org_id,
                    MatchingRun.application_id == app.id,
                )
            )
            if job and job.requirements and not existing_match:
                res = MatchingService(self.db).run_for_application(
                    org_id=org_id,
                    actor_user_id=actor_user_id,
                    actor_role=None,
                    application_id=app.id,
                    skip_role_check=True,
                )
                actions.append(f"Auto-matched against job ({res.coverage_percent:.0f}% coverage)")
        except Exception as exc:
            self.db.rollback()
            logger.warning("autopilot match step failed: %s", type(exc).__name__)

        # 2. Reload fresh app and auto-queue confirmation email draft
        try:
            app = self.app_repo.get_by_id(org_id, application_id)
            if app and self._queue_comm_draft(
                org=org,
                app=app,
                comm_type="application_confirmation",
                actor_user_id=actor_user_id,
                tone="warm",
            ):
                actions.append("Queued confirmation email draft")
        except Exception as exc:
            self.db.rollback()
            logger.warning("autopilot confirmation draft failed: %s", type(exc).__name__)

        if actions:
            self.audit_repo.log(
                organization_id=org_id,
                actor_user_id=actor_user_id,
                entity_type="application",
                entity_id=application_id,
                action="autopilot_triggered",
                metadata={"event": "application_received", "actions_count": len(actions)},
            )
            self.db.commit()
        return actions

    def on_stage_changed(
        self,
        *,
        org_id: str,
        application_id: str,
        previous_stage: str,
        new_stage: str,
        actor_user_id: str | None = None,
    ) -> list[str]:
        """Prepare stage-specific drafts, interview packs, or onboarding records automatically."""
        if previous_stage == new_stage:
            return []
        enabled, org = self._is_enabled(org_id)
        if not enabled or org is None:
            return []

        actions: list[str] = []
        app = self.app_repo.get_by_id(org_id, application_id)
        if not app:
            return []

        if new_stage == "interview":
            interview: Interview | None = None
            try:
                interview = self.db.scalar(
                    select(Interview)
                    .options(selectinload(Interview.questions))
                    .where(
                        Interview.organization_id == org_id,
                        Interview.application_id == app.id,
                    )
                    .order_by(Interview.created_at.desc())
                )
                job_title = app.job.title if app.job else "Role"
                cand_name = app.candidate.full_name if app.candidate else "Candidate"
                if not interview:
                    invite_text = (
                        f"Subject: Interview Invitation — {job_title} (Technical Round 1)\n\n"
                        f"Hi {cand_name},\n\n"
                        f"We would like to invite you to Technical Round 1 for the {job_title} "
                        "role.\nTime: Date/time to be confirmed (Asia/Kolkata)\n"
                        "Duration: 45 minutes\nLocation / Link: To be shared\n\n"
                        "(Autopilot draft — review before sending.)"
                    )
                    interview = Interview(
                        organization_id=org_id,
                        application_id=app.id,
                        interviewer_id=actor_user_id,
                        round_name="Technical Round 1",
                        interview_type="technical",
                        duration_minutes=45,
                        timezone=org.default_timezone or "Asia/Kolkata",
                        invitation_draft=invite_text,
                    )
                    self.db.add(interview)
                    self.db.flush()
                    self.audit_repo.log(
                        organization_id=org_id,
                        actor_user_id=actor_user_id,
                        entity_type="interview",
                        entity_id=interview.id,
                        action="autopilot_interview_created",
                        metadata={"application_id": app.id},
                    )
                    self.db.commit()
                    actions.append("Created draft interview round")

                # Generate gap-grounded questions if round has none yet
                interview = self.db.scalar(
                    select(Interview)
                    .execution_options(populate_existing=True)
                    .options(selectinload(Interview.questions))
                    .where(Interview.id == interview.id)
                )
                if interview and len(interview.questions) == 0:
                    job = self.job_repo.get_by_id(org_id, app.job_id)
                    req_labels = [r.label for r in job.requirements] if job else []
                    latest_match = self.db.scalar(
                        select(MatchingRun)
                        .options(selectinload(MatchingRun.evidence_items))
                        .where(
                            MatchingRun.organization_id == org_id,
                            MatchingRun.application_id == app.id,
                        )
                        .order_by(MatchingRun.created_at.desc())
                    )
                    gaps = (
                        [
                            e.requirement_label
                            for e in latest_match.evidence_items
                            if e.evidence_status in ("needs_verification", "not_found")
                        ]
                        if latest_match
                        else []
                    )
                    router = create_ai_router(
                        db=self.db,
                        organization_id=org_id,
                        triggered_by_id=actor_user_id,
                    )
                    pack, _prov, _model = generate_interview_pack_with_router(
                        job_title=job_title,
                        requirements=req_labels,
                        verification_gaps=gaps,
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
                    actions.append(f"Drafted {len(pack.questions)} gap-based questions")

                # Queue interview invitation draft
                app_fresh = self.app_repo.get_by_id(org_id, application_id)
                if app_fresh and interview:
                    ctx = (
                        f"Round: {interview.round_name}\n"
                        f"Duration: {interview.duration_minutes} minutes\n"
                        f"Timezone: {interview.timezone}\n"
                        "Date & Time: [Confirm Date/Time]\n"
                        "Meeting Link / Location: [Insert Video Link]"
                    )
                    if self._queue_comm_draft(
                        org=org,
                        app=app_fresh,
                        comm_type="interview_invitation",
                        actor_user_id=actor_user_id,
                        interview_context=ctx,
                    ):
                        actions.append("Queued interview invite draft")
            except Exception as exc:
                self.db.rollback()
                logger.warning("autopilot interview stage failed: %s", type(exc).__name__)

        elif new_stage == "selected":
            try:
                existing_onb = self.db.scalar(
                    select(OnboardingRecord).where(
                        OnboardingRecord.organization_id == org_id,
                        OnboardingRecord.application_id == app.id,
                    )
                )
                if not existing_onb:
                    job_title = app.job.title if app.job else "Role"
                    cand_name = app.candidate.full_name if app.candidate else "Candidate"
                    offer_text = (
                        f"Offer Summary Draft — {job_title}\n"
                        f"Candidate: {cand_name}\n"
                        "Tentative Joining Date: [Confirm Date]\n"
                        "Compensation & Terms: [Insert human-approved offer terms]\n\n"
                        "(Autopilot internal draft — review before sharing.)"
                    )
                    rec = OnboardingRecord(
                        organization_id=org_id,
                        application_id=app.id,
                        status=OnboardingStatus.PENDING.value,
                        checklist=[dict(item) for item in DEFAULT_CHECKLIST],
                        offer_draft=offer_text,
                    )
                    self.db.add(rec)
                    self.db.flush()
                    self.audit_repo.log(
                        organization_id=org_id,
                        actor_user_id=actor_user_id,
                        entity_type="onboarding",
                        entity_id=rec.id,
                        action="autopilot_onboarding_initialized",
                        metadata={"application_id": app.id},
                    )
                    self.db.commit()
                    actions.append("Initialized onboarding checklist & offer draft")
            except Exception as exc:
                self.db.rollback()
                logger.warning("autopilot onboarding init failed: %s", type(exc).__name__)

            try:
                app_fresh = self.app_repo.get_by_id(org_id, application_id)
                if app_fresh and self._queue_comm_draft(
                    org=org,
                    app=app_fresh,
                    comm_type="follow_up",
                    actor_user_id=actor_user_id,
                    tone="warm",
                ):
                    actions.append("Queued candidate follow-up draft")
            except Exception as exc:
                self.db.rollback()
                logger.warning("autopilot selected draft failed: %s", type(exc).__name__)

        elif new_stage in ("shortlisted", "rejected"):
            try:
                app_fresh = self.app_repo.get_by_id(org_id, application_id)
                if app_fresh and self._queue_comm_draft(
                    org=org,
                    app=app_fresh,
                    comm_type="status_update",
                    actor_user_id=actor_user_id,
                    tone="warm" if new_stage == "shortlisted" else "professional",
                ):
                    actions.append(f"Queued {new_stage} status update draft")
            except Exception as exc:
                self.db.rollback()
                logger.warning("autopilot status draft failed: %s", type(exc).__name__)

        if actions:
            self.audit_repo.log(
                organization_id=org_id,
                actor_user_id=actor_user_id,
                entity_type="application",
                entity_id=application_id,
                action="autopilot_triggered",
                metadata={
                    "event": "stage_changed",
                    "from": previous_stage,
                    "to": new_stage,
                    "actions_count": len(actions),
                },
            )
            self.db.commit()
        return actions
