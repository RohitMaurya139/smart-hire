from __future__ import annotations

from app.core.exceptions import NotFoundError
from app.models.entities import (
    Application,
    Interview,
    InterviewFeedback,
    InterviewQuestion,
    MatchingRun,
)
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.schemas.phase3 import (
    GenerateQuestionsRequest,
    InterviewCreateRequest,
    InterviewFeedbackCreateRequest,
    InterviewQuestionResponse,
    InterviewResponse,
    InterviewStatusUpdateRequest,
    InterviewUpdateRequest,
    QuestionUpdateRequest,
)
from app.services.ai_service import create_ai_router
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ai_engine.workflows.interview_prep import generate_interview_pack_with_router


class InterviewService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def _to_response(self, interview: Interview, app: Application | None) -> InterviewResponse:
        return InterviewResponse(
            id=interview.id,
            organization_id=interview.organization_id,
            application_id=interview.application_id,
            job_title=app.job.title if (app and app.job) else "",
            candidate_name=app.candidate.full_name if (app and app.candidate) else "",
            round_name=interview.round_name,
            interview_type=interview.interview_type,
            scheduled_start=interview.scheduled_start,
            duration_minutes=interview.duration_minutes,
            timezone=interview.timezone,
            meeting_location=interview.meeting_location,
            status=interview.status,
            invitation_draft=interview.invitation_draft,
            created_at=interview.created_at,
            questions=[InterviewQuestionResponse.model_validate(q) for q in interview.questions],
            feedback_entries=list(interview.feedback_entries),  # type: ignore[arg-type]
        )

    def _get_or_404(self, org_id: str, interview_id: str) -> Interview:
        obj = self.db.scalar(
            select(Interview)
            .execution_options(populate_existing=True)
            .options(
                selectinload(Interview.questions),
                selectinload(Interview.feedback_entries),
            )
            .where(Interview.organization_id == org_id, Interview.id == interview_id)
        )
        if not obj:
            raise NotFoundError("Interview not found.")
        return obj

    def list_interviews(self, *, org_id: str) -> list[InterviewResponse]:
        items = list(
            self.db.scalars(
                select(Interview)
                .options(
                    selectinload(Interview.questions),
                    selectinload(Interview.feedback_entries),
                )
                .where(Interview.organization_id == org_id)
                .order_by(Interview.created_at.desc())
            ).all()
        )
        app_map: dict[str, Application] = {}
        for item in items:
            if item.application_id not in app_map:
                loaded = self.app_repo.get_by_id(org_id, item.application_id)
                if loaded:
                    app_map[item.application_id] = loaded
        return [self._to_response(i, app_map.get(i.application_id)) for i in items]

    def get_interview(self, *, org_id: str, interview_id: str) -> InterviewResponse:
        obj = self._get_or_404(org_id, interview_id)
        app = self.app_repo.get_by_id(org_id, obj.application_id)
        return self._to_response(obj, app)

    def create_interview(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: InterviewCreateRequest,
    ) -> InterviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        app = self.app_repo.get_by_id(org_id, payload.application_id)
        if not app:
            raise NotFoundError("Application not found.")

        when_text = (
            f"{payload.scheduled_start.isoformat()} ({payload.timezone})"
            if payload.scheduled_start
            else f"Date/time to be confirmed ({payload.timezone})"
        )
        invite_draft = (
            f"Subject: Interview Invitation — {app.job.title} ({payload.round_name})\n\n"
            f"Hi {app.candidate.full_name},\n\n"
            f"We would like to invite you to {payload.round_name} for the {app.job.title} role.\n"
            f"Time: {when_text}\n"
            f"Duration: {payload.duration_minutes} minutes\n"
            f"Location / Link: {payload.meeting_location or 'To be shared'}\n\n"
            "Please reply to confirm your availability. (Editable draft — review before sending.)"
        )
        interview = Interview(
            organization_id=org_id,
            application_id=app.id,
            interviewer_id=actor_user_id,
            round_name=payload.round_name.strip(),
            interview_type=payload.interview_type.value,
            scheduled_start=payload.scheduled_start,
            duration_minutes=payload.duration_minutes,
            timezone=payload.timezone.strip() or "Asia/Kolkata",
            meeting_location=payload.meeting_location,
            invitation_draft=invite_draft,
        )
        self.db.add(interview)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="interview",
            entity_id=interview.id,
            action="interview_scheduled",
            metadata={"round": interview.round_name, "timezone": interview.timezone},
        )
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=interview.id)

    def update_status(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        interview_id: str,
        payload: InterviewStatusUpdateRequest,
    ) -> InterviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        obj = self._get_or_404(org_id, interview_id)
        prev = obj.status
        obj.status = payload.status.value
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="interview",
            entity_id=obj.id,
            action="interview_status_changed",
            metadata={"from": prev, "to": obj.status},
        )
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=obj.id)

    def update_interview(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        interview_id: str,
        payload: InterviewUpdateRequest,
    ) -> InterviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        obj = self._get_or_404(org_id, interview_id)
        app = self.app_repo.get_by_id(org_id, obj.application_id)

        if payload.round_name is not None:
            obj.round_name = payload.round_name.strip()
        if "scheduled_start" in payload.model_fields_set:
            obj.scheduled_start = payload.scheduled_start
        if payload.duration_minutes is not None:
            obj.duration_minutes = payload.duration_minutes
        if payload.timezone is not None:
            obj.timezone = payload.timezone.strip() or "Asia/Kolkata"
        if "meeting_location" in payload.model_fields_set:
            obj.meeting_location = payload.meeting_location
        if payload.status is not None:
            obj.status = payload.status.value

        when_text = (
            f"{obj.scheduled_start.isoformat()} ({obj.timezone})"
            if obj.scheduled_start
            else f"Date/time to be confirmed ({obj.timezone})"
        )
        job_title = app.job.title if (app and app.job) else "Open Role"
        cand_name = app.candidate.full_name if (app and app.candidate) else "Candidate"
        obj.invitation_draft = (
            f"Subject: Interview Invitation — {job_title} ({obj.round_name})\n\n"
            f"Hi {cand_name},\n\n"
            f"We would like to invite you to {obj.round_name} for the {job_title} role.\n"
            f"Time: {when_text}\n"
            f"Duration: {obj.duration_minutes} minutes\n"
            f"Location / Link: {obj.meeting_location or 'To be shared'}\n\n"
            "Please reply to confirm your availability. (Editable draft — review before sending.)"
        )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="interview",
            entity_id=obj.id,
            action="interview_updated",
            metadata={"status": obj.status, "timezone": obj.timezone},
        )
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=obj.id)

    def generate_questions(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        interview_id: str,
        payload: GenerateQuestionsRequest,
    ) -> InterviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        interview = self._get_or_404(org_id, interview_id)
        app = self.app_repo.get_by_id(org_id, interview.application_id)
        if not app:
            raise NotFoundError("Application not found.")
        job = self.job_repo.get_by_id(org_id, app.job_id)
        req_labels = [r.label for r in job.requirements] if job else []

        # Pull any needs_verification / not_found gaps from latest matching run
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
        pack, provider, model = generate_interview_pack_with_router(
            job_title=app.job.title if app.job else "Role",
            requirements=req_labels,
            verification_gaps=gaps,
            difficulty=payload.difficulty.value,
            count=payload.count,
            router=router,
        )

        start_order = len(interview.questions)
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
                    is_approved=False,  # Human approval mandatory
                    sort_order=start_order + idx,
                )
            )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="interview",
            entity_id=interview.id,
            action="interview_questions_generated",
            metadata={"provider": provider, "model": model, "count": len(pack.questions)},
        )
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=interview.id)

    def update_question(
        self,
        *,
        org_id: str,
        actor_role: str,
        interview_id: str,
        question_id: str,
        payload: QuestionUpdateRequest,
    ) -> InterviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        q = self.db.scalar(
            select(InterviewQuestion).where(
                InterviewQuestion.organization_id == org_id,
                InterviewQuestion.interview_id == interview_id,
                InterviewQuestion.id == question_id,
            )
        )
        if not q:
            raise NotFoundError("Interview question not found.")
        if payload.question_text is not None:
            q.question_text = payload.question_text.strip()
            q.source_origin = "human_edited"
        if payload.rubric_guidance is not None:
            q.rubric_guidance = payload.rubric_guidance.strip()
        if payload.is_approved is not None:
            q.is_approved = payload.is_approved
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=interview_id)

    def submit_feedback(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        interview_id: str,
        payload: InterviewFeedbackCreateRequest,
    ) -> InterviewResponse:
        # Both recruiters and assigned interviewers can submit human feedback
        interview = self._get_or_404(org_id, interview_id)
        fb = InterviewFeedback(
            organization_id=org_id,
            interview_id=interview.id,
            reviewer_id=actor_user_id,
            rubric_scores=payload.rubric_scores,
            strengths=payload.strengths.strip(),
            concerns=payload.concerns.strip(),
            recommendation=payload.recommendation.strip() or "discuss",
            raw_notes=payload.raw_notes.strip(),
        )
        self.db.add(fb)
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="interview",
            entity_id=interview.id,
            action="interview_feedback_submitted",
            metadata={"recommendation": fb.recommendation},
        )
        self.db.commit()
        return self.get_interview(org_id=org_id, interview_id=interview.id)
