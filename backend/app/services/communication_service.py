from __future__ import annotations

from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError
from app.db.base import utc_now
from app.models.entities import Application, Communication, Interview, Organization
from app.models.enums import CommunicationStatus
from app.permissions.roles import ADMIN_ROLES, RECRUITING_ROLES, require_role
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.repositories.communication_repo import CommunicationRepository
from app.schemas.phase4 import (
    CommunicationDraftRequest,
    CommunicationMarkSentRequest,
    CommunicationResponse,
    CommunicationUpdateRequest,
    EmailConfigStatusResponse,
)
from app.services.ai_service import create_ai_router
from app.services.email_service import resolve_org_email_config, send_candidate_email
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai_engine.workflows.comm_drafter import draft_communication_with_router


class CommunicationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.comm_repo = CommunicationRepository(db)
        self.app_repo = ApplicationRepository(db)
        self.audit_repo = AuditRepository(db)

    def _to_response(self, comm: Communication, app: Application | None) -> CommunicationResponse:
        return CommunicationResponse(
            id=comm.id,
            organization_id=comm.organization_id,
            application_id=comm.application_id,
            job_title=app.job.title if (app and app.job) else "",
            candidate_name=app.candidate.full_name if (app and app.candidate) else "",
            recipient_email=comm.recipient_email,
            comm_type=comm.comm_type,
            subject=comm.subject,
            body_draft=comm.body_draft,
            status=comm.status,
            source_origin=comm.source_origin,
            placeholders_to_verify=list(comm.placeholders_to_verify or []),
            approved_by_id=comm.approved_by_id,
            approved_at=comm.approved_at,
            sent_at=comm.sent_at,
            delivery_error=comm.delivery_error,
            created_at=comm.created_at,
        )

    def get_email_config_status(
        self,
        *,
        org_id: str,
        actor_role: str,
    ) -> EmailConfigStatusResponse:
        require_role(actor_role, RECRUITING_ROLES)
        cfg = get_settings()
        org = self.db.scalar(select(Organization).where(Organization.id == org_id))
        resolved = resolve_org_email_config(org, settings=cfg)
        return EmailConfigStatusResponse(
            email_backend=(cfg.email_backend or "sandbox").strip().lower(),
            mode=resolved.mode,
            smtp_configured=resolved.smtp_configured,
            from_email=resolved.from_email,
            from_name=resolved.from_name,
            reply_to=resolved.reply_to,
        )

    def list_communications(
        self,
        *,
        org_id: str,
        actor_role: str,
        application_id: str | None = None,
        status: str | None = None,
    ) -> list[CommunicationResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        items = self.comm_repo.list_for_org(
            org_id,
            application_id=application_id,
            status=status,
        )
        app_map: dict[str, Application] = {}
        for item in items:
            if item.application_id not in app_map:
                loaded = self.app_repo.get_by_id(org_id, item.application_id)
                if loaded:
                    app_map[item.application_id] = loaded
        return [self._to_response(item, app_map.get(item.application_id)) for item in items]

    def get_communication(self, *, org_id: str, comm_id: str) -> CommunicationResponse:
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        app = self.app_repo.get_by_id(org_id, comm.application_id)
        return self._to_response(comm, app)

    def draft_communication(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: CommunicationDraftRequest,
    ) -> CommunicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        app = self.app_repo.get_by_id(org_id, payload.application_id)
        if not app:
            raise NotFoundError("Application not found.")

        org = self.db.scalar(select(Organization).where(Organization.id == org_id))
        interview_context: str | None = None
        if payload.interview_id:
            interview = self.db.scalar(
                select(Interview).where(
                    Interview.organization_id == org_id,
                    Interview.id == payload.interview_id,
                )
            )
            if not interview:
                raise NotFoundError("Interview not found.")
            when = (
                f"{interview.scheduled_start.isoformat()} ({interview.timezone})"
                if interview.scheduled_start
                else f"To be confirmed ({interview.timezone})"
            )
            interview_context = (
                f"Round: {interview.round_name}\n"
                f"Date & Time: {when}\n"
                f"Duration: {interview.duration_minutes} minutes\n"
                f"Meeting Link / Location: {interview.meeting_location or 'To be shared'}"
            )

        router = create_ai_router(
            db=self.db,
            organization_id=org_id,
            triggered_by_id=actor_user_id,
        )
        draft, provider, model = draft_communication_with_router(
            comm_type=payload.comm_type.value,
            candidate_name=app.candidate.full_name if app.candidate else "Candidate",
            job_title=app.job.title if app.job else "Open Role",
            organization_name=org.name if org else "SmartHire Workspace",
            stage=app.stage,
            tone=payload.tone,
            custom_notes=payload.custom_notes,
            interview_context=interview_context,
            router=router,
        )

        comm = Communication(
            organization_id=org_id,
            application_id=app.id,
            author_id=actor_user_id,
            comm_type=payload.comm_type.value,
            recipient_email=app.candidate.email if app.candidate else "",
            subject=draft.subject.strip(),
            body_draft=draft.body_draft.strip(),
            status=CommunicationStatus.DRAFT.value,
            source_origin="ai_draft",
            placeholders_to_verify=list(draft.placeholders_to_verify),
        )
        self.comm_repo.add(comm)
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action="communication_drafted",
            metadata={
                "comm_type": comm.comm_type,
                "provider": provider,
                "model": model,
            },
        )
        self.db.commit()
        return self.get_communication(org_id=org_id, comm_id=comm.id)

    def update_draft(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        comm_id: str,
        payload: CommunicationUpdateRequest,
    ) -> CommunicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        if comm.status in (
            CommunicationStatus.SENT_SANDBOX.value,
            CommunicationStatus.SENT.value,
            CommunicationStatus.CANCELLED.value,
        ):
            raise ConflictError(
                f"Cannot edit a communication in '{comm.status}' state.",
                code="COMM_LOCKED",
            )

        if payload.subject is not None:
            comm.subject = payload.subject.strip()
        if payload.body_draft is not None:
            comm.body_draft = payload.body_draft.strip()
        if payload.subject is not None or payload.body_draft is not None:
            comm.source_origin = "human_edited"
            # Editing resets approval so the revised text must be explicitly re-approved
            comm.status = CommunicationStatus.DRAFT.value
            comm.approved_by_id = None
            comm.approved_at = None

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action="communication_edited",
            metadata={"comm_type": comm.comm_type},
        )
        self.db.commit()
        return self.get_communication(org_id=org_id, comm_id=comm.id)

    def approve(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        comm_id: str,
    ) -> CommunicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        if comm.status == CommunicationStatus.CANCELLED.value:
            raise ConflictError(
                "Cancelled communications cannot be approved.",
                code="COMM_CANCELLED",
            )
        comm.status = CommunicationStatus.APPROVED.value
        comm.approved_by_id = actor_user_id
        comm.approved_at = utc_now()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action="communication_approved",
            metadata={"comm_type": comm.comm_type},
        )
        self.db.commit()
        return self.get_communication(org_id=org_id, comm_id=comm.id)

    def mark_sent(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        comm_id: str,
        payload: CommunicationMarkSentRequest,
    ) -> CommunicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        if comm.status not in (
            CommunicationStatus.APPROVED.value,
            CommunicationStatus.COPIED.value,
            CommunicationStatus.SENT_SANDBOX.value,
        ):
            raise ConflictError(
                "Human approval is required before copying or logging sandbox send.",
                code="COMM_APPROVAL_REQUIRED",
            )
        comm.status = payload.delivery_mode
        comm.sent_at = utc_now()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action=(
                "communication_copied"
                if payload.delivery_mode == "copied"
                else "communication_sent_sandbox"
            ),
            metadata={"comm_type": comm.comm_type, "delivery_mode": payload.delivery_mode},
        )
        self.db.commit()
        return self.get_communication(org_id=org_id, comm_id=comm.id)

    def send_approved(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        comm_id: str,
    ) -> CommunicationResponse:
        require_role(actor_role, RECRUITING_ROLES)
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        if comm.status not in (
            CommunicationStatus.APPROVED.value,
            CommunicationStatus.COPIED.value,
            CommunicationStatus.FAILED.value,
        ):
            raise ConflictError(
                "Human approval is required before sending an email.",
                code="COMM_APPROVAL_REQUIRED",
            )
        org = self.db.scalar(select(Organization).where(Organization.id == org_id))
        delivery = send_candidate_email(
            to_email=comm.recipient_email,
            subject=comm.subject,
            body_text=comm.body_draft,
            organization=org,
        )
        comm.status = delivery.status
        comm.delivery_error = delivery.error_summary
        if delivery.ok:
            comm.sent_at = utc_now()
        action_name = (
            "communication_sent"
            if delivery.status == "sent"
            else (
                "communication_sent_sandbox"
                if delivery.status == "sent_sandbox"
                else "communication_send_failed"
            )
        )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm.id,
            action=action_name,
            metadata={"comm_type": comm.comm_type, "status": delivery.status},
        )
        self.db.commit()
        return self.get_communication(org_id=org_id, comm_id=comm.id)

    def delete(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        comm_id: str,
    ) -> None:
        require_role(actor_role, ADMIN_ROLES)
        comm = self.comm_repo.get_by_id(org_id, comm_id)
        if not comm:
            raise NotFoundError("Communication draft not found.")
        comm_type = comm.comm_type
        self.comm_repo.delete(comm)
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="communication",
            entity_id=comm_id,
            action="communication_deleted",
            metadata={"comm_type": comm_type},
        )
        self.db.commit()
