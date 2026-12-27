from __future__ import annotations

import csv
import io

from app.core.exceptions import NotFoundError
from app.db.base import utc_now
from app.models.entities import Application, Candidate
from app.models.enums import ApplicationStage
from app.permissions.roles import ADMIN_ROLES, RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.candidate_repo import CandidateRepository
from app.repositories.job_repo import JobRepository
from app.schemas.candidate import (
    CandidateApplicationBrief,
    CandidateCreateRequest,
    CandidateResponse,
    CandidateUpdateRequest,
)
from app.schemas.common import PaginatedResponse
from app.services.autopilot_service import AutopilotService
from sqlalchemy.orm import Session


class CandidateService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.candidate_repo = CandidateRepository(db)
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def _to_response(self, candidate: Candidate) -> CandidateResponse:
        return CandidateResponse(
            id=candidate.id,
            organization_id=candidate.organization_id,
            full_name=candidate.full_name,
            email=candidate.email,
            phone=candidate.phone,
            location=candidate.location,
            current_title=candidate.current_title,
            total_experience_years=candidate.total_experience_years,
            linkedin_url=candidate.linkedin_url,
            portfolio_url=candidate.portfolio_url,
            summary=candidate.summary,
            skills=list(candidate.skills or []),
            source=candidate.source,
            consent_given=candidate.consent_given,
            consent_at=candidate.consent_at,
            manually_edited=candidate.manually_edited,
            created_at=candidate.created_at,
            updated_at=candidate.updated_at,
            applications=[
                CandidateApplicationBrief(
                    id=app.id,
                    job_id=app.job_id,
                    job_title=app.job.title if app.job else "",
                    stage=app.stage,
                    stage_updated_at=app.stage_updated_at,
                )
                for app in candidate.applications
            ],
        )

    def list_candidates(
        self,
        *,
        org_id: str,
        actor_role: str,
        search: str | None = None,
        location: str | None = None,
        min_experience: float | None = None,
        max_experience: float | None = None,
        skill: str | None = None,
        consent_only: bool = False,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedResponse[CandidateResponse]:
        require_role(actor_role, RECRUITING_ROLES)
        items, total = self.candidate_repo.list_for_org(
            org_id,
            search=search,
            location=location,
            min_experience=min_experience,
            max_experience=max_experience,
            skill=skill,
            consent_only=consent_only,
            page=page,
            page_size=page_size,
        )
        return PaginatedResponse.build(
            items=[self._to_response(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    def export_candidates_csv(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        search: str | None = None,
        location: str | None = None,
        skill: str | None = None,
        consent_only: bool = False,
    ) -> str:
        """Export privacy-safe CSV (omits email/phone/resume; neutralizes formulas)."""
        require_role(actor_role, ADMIN_ROLES)
        items, _ = self.candidate_repo.list_for_org(
            org_id,
            search=search,
            location=location,
            skill=skill,
            consent_only=consent_only,
            page=1,
            page_size=5000,
        )

        def safe_cell(val: object) -> str:
            text = "" if val is None else str(val)
            if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
                return f"'{text}"
            return text

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(
            [
                "id",
                "full_name",
                "current_title",
                "location",
                "total_experience_years",
                "skills",
                "source",
                "consent_given",
                "application_count",
                "created_at",
            ]
        )
        for c in items:
            writer.writerow(
                [
                    safe_cell(c.id),
                    safe_cell(c.full_name),
                    safe_cell(c.current_title),
                    safe_cell(c.location),
                    safe_cell(c.total_experience_years),
                    safe_cell("; ".join(c.skills or [])),
                    safe_cell(c.source),
                    safe_cell(c.consent_given),
                    len(c.applications),
                    safe_cell(c.created_at.isoformat() if c.created_at else ""),
                ]
            )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="candidate",
            entity_id=org_id,
            action="candidates_exported",
            metadata={"row_count": len(items), "privacy_safe": True},
        )
        self.db.commit()
        return buf.getvalue()

    def get_candidate(
        self,
        *,
        org_id: str,
        actor_role: str,
        candidate_id: str,
    ) -> CandidateResponse:
        require_role(actor_role, RECRUITING_ROLES)
        candidate = self.candidate_repo.get_by_id(org_id, candidate_id)
        if not candidate:
            raise NotFoundError("Candidate not found.")
        return self._to_response(candidate)

    def create_candidate(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: CandidateCreateRequest,
    ) -> CandidateResponse:
        require_role(actor_role, RECRUITING_ROLES)
        candidate = Candidate(
            organization_id=org_id,
            full_name=payload.full_name.strip(),
            email=payload.email,
            phone=payload.phone.strip() if payload.phone else None,
            location=payload.location.strip() if payload.location else None,
            current_title=payload.current_title.strip() if payload.current_title else None,
            total_experience_years=payload.total_experience_years,
            linkedin_url=payload.linkedin_url.strip() if payload.linkedin_url else None,
            portfolio_url=payload.portfolio_url.strip() if payload.portfolio_url else None,
            summary=payload.summary.strip() if payload.summary else None,
            skills=payload.skills,
            source=payload.source,
            consent_given=payload.consent_given,
            consent_at=utc_now() if payload.consent_given else None,
            consent_version="v1" if payload.consent_given else None,
        )
        self.db.add(candidate)
        self.db.flush()

        created_app_id: str | None = None
        if payload.job_id:
            job = self.job_repo.get_by_id(org_id, payload.job_id)
            if not job:
                raise NotFoundError("Selected job not found in this workspace.")
            app = Application(
                organization_id=org_id,
                job_id=job.id,
                candidate_id=candidate.id,
                stage=ApplicationStage.APPLIED.value,
                source="recruiter_added",
                stage_updated_by_id=actor_user_id,
            )
            self.db.add(app)
            self.db.flush()
            created_app_id = app.id

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="candidate",
            entity_id=candidate.id,
            action="candidate_created",
            metadata={"source": candidate.source, "linked_job": bool(payload.job_id)},
        )
        self.db.commit()
        if created_app_id:
            AutopilotService(self.db).on_application_received(
                org_id=org_id,
                application_id=created_app_id,
                actor_user_id=actor_user_id,
            )
        return self.get_candidate(org_id=org_id, actor_role=actor_role, candidate_id=candidate.id)

    def update_candidate(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        candidate_id: str,
        payload: CandidateUpdateRequest,
    ) -> CandidateResponse:
        require_role(actor_role, RECRUITING_ROLES)
        candidate = self.candidate_repo.get_by_id(org_id, candidate_id)
        if not candidate:
            raise NotFoundError("Candidate not found.")

        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(candidate, field, value.strip() if isinstance(value, str) else value)
        candidate.manually_edited = True

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="candidate",
            entity_id=candidate.id,
            action="candidate_updated",
            metadata={"fields": sorted(updates.keys())},
        )
        self.db.commit()
        return self.get_candidate(org_id=org_id, actor_role=actor_role, candidate_id=candidate.id)

    def delete_candidate(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        candidate_id: str,
    ) -> None:
        require_role(actor_role, ADMIN_ROLES)
        candidate = self.candidate_repo.get_by_id(org_id, candidate_id)
        if not candidate:
            raise NotFoundError("Candidate not found.")
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="candidate",
            entity_id=candidate.id,
            action="candidate_deleted",
            metadata={"erasure": True},
        )
        self.db.delete(candidate)
        self.db.commit()
