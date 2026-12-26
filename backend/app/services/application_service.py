from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.db.base import utc_now
from app.models.entities import Application
from app.models.enums import ApplicationStage
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.job_repo import JobRepository
from app.schemas.application import (
    ApplicationCreateRequest,
    ApplicationNotesUpdateRequest,
    ApplicationResponse,
    ApplicationStageUpdateRequest,
)
from app.schemas.common import PaginatedResponse
from app.services.autopilot_service import AutopilotService
from sqlalchemy.orm import Session


class ApplicationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.job_repo = JobRepository(db)
        self.candidate_repo = CandidateRepository(db)
        self.audit_repo = AuditRepository(db)

    def _to_response(
        self, app: Application, *, autopilot_actions: list[str] | None = None
    ) -> ApplicationResponse:
        return ApplicationResponse(
            id=app.id,
            organization_id=app.organization_id,
            job_id=app.job_id,
            job_title=app.job.title if app.job else "",
            candidate_id=app.candidate_id,
            candidate_name=app.candidate.full_name if app.candidate else "",
            candidate_email=app.candidate.email if app.candidate else "",
            candidate_title=app.candidate.current_title if app.candidate else None,
            candidate_location=app.candidate.location if app.candidate else None,
            stage=app.stage,
            source=app.source,
            cover_note=app.cover_note,
            recruiter_notes=app.recruiter_notes,
            decision_reason=app.decision_reason,
            stage_updated_at=app.stage_updated_at,
            created_at=app.created_at,
            updated_at=app.updated_at,
            autopilot_actions=list(autopilot_actions or []),
        )

    def list_applications(
        self,
        *,
        org_id: str,
        actor_role: str,
        job_id: str | None = None,
        candidate_id: str | None = None,
        stage: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> PaginatedResponse[ApplicationResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        items, total = self.app_repo.list_for_org(
            org_id,
            job_id=job_id,
            candidate_id=candidate_id,
            stage=stage,
            page=page,
            page_size=page_size,
        )
        return PaginatedResponse.build(
            items=[self._to_response(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def create_application(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: ApplicationCreateRequest,
    ) -> ApplicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        job = self.job_repo.get_by_id(org_id, payload.job_id)
        if not job:
            raise NotFoundError("Job not found.")
        candidate = self.candidate_repo.get_by_id(org_id, payload.candidate_id)
        if not candidate:
            raise NotFoundError("Candidate not found.")

        existing = self.app_repo.get_by_job_and_candidate(org_id, job.id, candidate.id)
        if existing:
            raise ConflictError(
                "This candidate already has an application for the selected job.",
                code="DUPLICATE_APPLICATION",
            )

        app = Application(
            organization_id=org_id,
            job_id=job.id,
            candidate_id=candidate.id,
            stage=ApplicationStage.APPLIED.value,
            source=payload.source,
            cover_note=payload.cover_note,
            stage_updated_by_id=actor_user_id,
        )
        self.db.add(app)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="application",
            entity_id=app.id,
            action="application_created",
            metadata={"job_id": job.id, "stage": app.stage},
        )
        self.db.commit()
        actions = AutopilotService(self.db).on_application_received(
            org_id=org_id,
            application_id=app.id,
            actor_user_id=actor_user_id,
        )
        loaded = self.app_repo.get_by_id(org_id, app.id)
        assert loaded is not None
        return self._to_response(loaded, autopilot_actions=actions)

    def update_stage(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        app_id: str,
        payload: ApplicationStageUpdateRequest,
    ) -> ApplicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        app = self.app_repo.get_by_id(org_id, app_id)
        if not app:
            raise NotFoundError("Application not found.")

        previous_stage = app.stage
        app.stage = payload.stage.value
        app.decision_reason = payload.decision_reason.strip() if payload.decision_reason else None
        app.stage_updated_by_id = actor_user_id
        app.stage_updated_at = utc_now()

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="application",
            entity_id=app.id,
            action="application_stage_changed",
            metadata={"from": previous_stage, "to": app.stage, "human_decision": True},
        )
        self.db.commit()
        actions = AutopilotService(self.db).on_stage_changed(
            org_id=org_id,
            application_id=app.id,
            previous_stage=previous_stage,
            new_stage=app.stage,
            actor_user_id=actor_user_id,
        )
        loaded = self.app_repo.get_by_id(org_id, app.id)
        assert loaded is not None
        return self._to_response(loaded, autopilot_actions=actions)

    def update_notes(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        app_id: str,
        payload: ApplicationNotesUpdateRequest,
    ) -> ApplicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        app = self.app_repo.get_by_id(org_id, app_id)
        if not app:
            raise NotFoundError("Application not found.")

        app.recruiter_notes = payload.recruiter_notes
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="application",
            entity_id=app.id,
            action="application_notes_updated",
            metadata={},
        )
        self.db.commit()
        loaded = self.app_repo.get_by_id(org_id, app.id)
        assert loaded is not None
        return self._to_response(loaded)
