from __future__ import annotations

from app.core.exceptions import ConflictError, NotFoundError
from app.models.entities import Application, OnboardingRecord
from app.models.enums import ApplicationStage, OnboardingStatus
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.application_repo import ApplicationRepository
from app.repositories.audit_repo import AuditRepository
from app.schemas.phase5 import (
    OnboardingCreateRequest,
    OnboardingResponse,
    OnboardingUpdateRequest,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

DEFAULT_CHECKLIST: list[dict[str, object]] = [
    {
        "id": "offer_review",
        "label": "Human review & finalize offer letter draft",
        "completed": False,
    },
    {"id": "documents", "label": "Collect joining documents & ID verification", "completed": False},
    {"id": "accounts", "label": "Provision email & workspace access", "completed": False},
    {"id": "welcome", "label": "Send welcome note & Day-1 schedule", "completed": False},
    {"id": "orientation", "label": "Complete Day-1 orientation check-in", "completed": False},
]


class OnboardingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.audit_repo = AuditRepository(db)

    def _to_response(self, record: OnboardingRecord, app: Application | None) -> OnboardingResponse:
        return OnboardingResponse(
            id=record.id,
            organization_id=record.organization_id,
            application_id=record.application_id,
            candidate_name=app.candidate.full_name if (app and app.candidate) else "",
            job_title=app.job.title if (app and app.job) else "",
            joining_date=record.joining_date,
            status=record.status,
            checklist=list(record.checklist or []),
            offer_draft=record.offer_draft,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )

    def _get_or_404(self, org_id: str, record_id: str) -> OnboardingRecord:
        obj = self.db.scalar(
            select(OnboardingRecord)
            .execution_options(populate_existing=True)
            .where(
                OnboardingRecord.organization_id == org_id,
                OnboardingRecord.id == record_id,
            )
        )
        if not obj:
            raise NotFoundError("Onboarding record not found.")
        return obj

    def list_records(self, *, org_id: str, actor_role: str) -> list[OnboardingResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        records = list(
            self.db.scalars(
                select(OnboardingRecord)
                .where(OnboardingRecord.organization_id == org_id)
                .order_by(OnboardingRecord.created_at.desc())
            ).all()
        )
        out: list[OnboardingResponse] = []
        for rec in records:
            app = self.app_repo.get_by_id(org_id, rec.application_id)
            out.append(self._to_response(rec, app))
        return out

    def create_record(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: OnboardingCreateRequest,
    ) -> OnboardingResponse:
        require_role(actor_role, RECRUITING_ROLES)
        app = self.app_repo.get_by_id(org_id, payload.application_id)
        if not app:
            raise NotFoundError("Application not found.")
        if app.stage != ApplicationStage.SELECTED.value:
            raise ConflictError(
                "Only applications in the 'selected' stage can start onboarding.",
                code="APP_NOT_SELECTED",
            )
        existing = self.db.scalar(
            select(OnboardingRecord).where(OnboardingRecord.application_id == app.id)
        )
        if existing:
            raise ConflictError(
                "An onboarding record already exists for this application.",
                code="ONBOARDING_EXISTS",
            )

        offer_text = payload.offer_draft.strip() or (
            f"Offer Summary Draft — {app.job.title if app.job else 'Role'}\n"
            f"Candidate: {app.candidate.full_name if app.candidate else 'Candidate'}\n"
            f"Tentative Joining Date: {payload.joining_date or '[Confirm Date]'}\n"
            "Compensation & Terms: [Insert human-approved offer terms]\n\n"
            "(Editable internal draft — never auto-sent.)"
        )
        record = OnboardingRecord(
            organization_id=org_id,
            application_id=app.id,
            joining_date=payload.joining_date,
            status=OnboardingStatus.PENDING.value,
            checklist=[dict(item) for item in DEFAULT_CHECKLIST],
            offer_draft=offer_text,
        )
        self.db.add(record)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="onboarding",
            entity_id=record.id,
            action="onboarding_created",
            metadata={"application_id": app.id},
        )
        self.db.commit()
        return self._to_response(self._get_or_404(org_id, record.id), app)

    def update_record(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        record_id: str,
        payload: OnboardingUpdateRequest,
    ) -> OnboardingResponse:
        require_role(actor_role, RECRUITING_ROLES)
        record = self._get_or_404(org_id, record_id)
        if "joining_date" in payload.model_fields_set:
            record.joining_date = payload.joining_date
        if payload.status is not None:
            record.status = payload.status.value
        if payload.checklist is not None:
            record.checklist = [item.model_dump() for item in payload.checklist]
        if payload.offer_draft is not None:
            record.offer_draft = payload.offer_draft
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="onboarding",
            entity_id=record.id,
            action="onboarding_updated",
            metadata={"status": record.status},
        )
        self.db.commit()
        app = self.app_repo.get_by_id(org_id, record.application_id)
        return self._to_response(self._get_or_404(org_id, record.id), app)
