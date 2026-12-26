from __future__ import annotations

from app.core.exceptions import BadRequestError, NotFoundError
from app.db.base import utc_now
from app.models.entities import Job, JobRequirement
from app.models.enums import JobStatus
from app.permissions.roles import ADMIN_ROLES, RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from app.schemas.common import PaginatedResponse
from app.schemas.job import (
    JobCreateRequest,
    JobRequirementInput,
    JobRequirementResponse,
    JobResponse,
    JobStatusUpdateRequest,
    JobUpdateRequest,
    PublicJobResponse,
)
from sqlalchemy.orm import Session


class JobService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def _validate_ranges(
        self,
        *,
        exp_min: int | None,
        exp_max: int | None,
        sal_min: int | None,
        sal_max: int | None,
    ) -> None:
        if exp_min is not None and exp_max is not None and exp_min > exp_max:
            raise BadRequestError("Minimum experience cannot exceed maximum experience.")
        if sal_min is not None and sal_max is not None and sal_min > sal_max:
            raise BadRequestError("Minimum salary cannot exceed maximum salary.")

    def _to_response(self, job: Job, application_count: int) -> JobResponse:
        return JobResponse(
            id=job.id,
            organization_id=job.organization_id,
            title=job.title,
            department=job.department,
            location=job.location,
            work_mode=job.work_mode,
            employment_type=job.employment_type,
            experience_min_years=job.experience_min_years,
            experience_max_years=job.experience_max_years,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            currency=job.currency,
            description=job.description,
            responsibilities=job.responsibilities,
            qualifications=job.qualifications,
            application_instructions=job.application_instructions,
            status=job.status,
            revision=job.revision,
            published_at=job.published_at,
            closing_date=job.closing_date,
            archived_at=job.archived_at,
            created_at=job.created_at,
            updated_at=job.updated_at,
            requirements=[JobRequirementResponse.model_validate(r) for r in job.requirements],
            application_count=application_count,
        )

    def _attach_requirements(self, org_id: str, job: Job, reqs: list[JobRequirementInput]) -> None:
        job.requirements.clear()
        for idx, item in enumerate(reqs):
            job.requirements.append(
                JobRequirement(
                    organization_id=org_id,
                    category=item.category.value,
                    label=item.label.strip(),
                    description=item.description.strip() if item.description else None,
                    importance=item.importance.value,
                    weight=item.weight,
                    sort_order=item.sort_order if item.sort_order else idx,
                )
            )

    def list_jobs(
        self,
        *,
        org_id: str,
        status: str | None = None,
        department: str | None = None,
        work_mode: str | None = None,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedResponse[JobResponse]:
        rows, total = self.job_repo.list_for_org(
            org_id,
            status=status,
            department=department,
            work_mode=work_mode,
            search=search,
            page=page,
            page_size=page_size,
        )
        items = [self._to_response(job, app_count) for job, app_count in rows]
        return PaginatedResponse.build(items=items, total=total, page=page, page_size=page_size)

    def get_job(self, *, org_id: str, job_id: str) -> JobResponse:
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")
        return self._to_response(job, self.job_repo.get_application_count(org_id, job.id))

    def create_job(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: JobCreateRequest,
    ) -> JobResponse:
        require_role(actor_role, RECRUITING_ROLES)
        self._validate_ranges(
            exp_min=payload.experience_min_years,
            exp_max=payload.experience_max_years,
            sal_min=payload.salary_min,
            sal_max=payload.salary_max,
        )

        job = Job(
            organization_id=org_id,
            created_by_id=actor_user_id,
            title=payload.title.strip(),
            department=payload.department.strip() if payload.department else None,
            location=payload.location.strip() if payload.location else None,
            work_mode=payload.work_mode.value,
            employment_type=payload.employment_type.value,
            experience_min_years=payload.experience_min_years,
            experience_max_years=payload.experience_max_years,
            salary_min=payload.salary_min,
            salary_max=payload.salary_max,
            currency=payload.currency.upper(),
            description=payload.description.strip(),
            responsibilities=payload.responsibilities,
            qualifications=payload.qualifications,
            application_instructions=payload.application_instructions,
            status=payload.status.value,
            closing_date=payload.closing_date,
            published_at=utc_now() if payload.status == JobStatus.PUBLISHED else None,
        )
        self._attach_requirements(org_id, job, payload.requirements)
        self.db.add(job)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="job",
            entity_id=job.id,
            action="job_created",
            metadata={"title": job.title, "status": job.status},
        )
        self.db.commit()
        return self.get_job(org_id=org_id, job_id=job.id)

    def update_job(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        job_id: str,
        payload: JobUpdateRequest,
    ) -> JobResponse:
        require_role(actor_role, RECRUITING_ROLES)
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")

        updates = payload.model_dump(exclude_unset=True)
        requirements = updates.pop("requirements", None)
        for field, value in updates.items():
            if hasattr(value, "value"):
                value = value.value
            if isinstance(value, str) and field in {"title", "department", "location"}:
                value = value.strip()
            if field == "currency" and isinstance(value, str):
                value = value.upper()
            setattr(job, field, value)

        self._validate_ranges(
            exp_min=job.experience_min_years,
            exp_max=job.experience_max_years,
            sal_min=job.salary_min,
            sal_max=job.salary_max,
        )
        if requirements is not None:
            parsed = [JobRequirementInput.model_validate(r) for r in payload.requirements or []]
            self._attach_requirements(org_id, job, parsed)

        job.revision += 1
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="job",
            entity_id=job.id,
            action="job_updated",
            metadata={"revision": job.revision},
        )
        self.db.commit()
        return self.get_job(org_id=org_id, job_id=job.id)

    def update_status(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        job_id: str,
        payload: JobStatusUpdateRequest,
    ) -> JobResponse:
        require_role(actor_role, RECRUITING_ROLES)
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")

        previous = job.status
        job.status = payload.status.value
        if payload.status == JobStatus.PUBLISHED and job.published_at is None:
            job.published_at = utc_now()
        if payload.status == JobStatus.ARCHIVED:
            job.archived_at = utc_now()

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="job",
            entity_id=job.id,
            action="job_status_changed",
            metadata={"from": previous, "to": job.status},
        )
        self.db.commit()
        return self.get_job(org_id=org_id, job_id=job.id)

    def delete_job(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        job_id: str,
    ) -> None:
        require_role(actor_role, ADMIN_ROLES)
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="job",
            entity_id=job.id,
            action="job_deleted",
            metadata={"title": job.title},
        )
        self.db.delete(job)
        self.db.commit()

    def list_public_jobs(
        self,
        *,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> PaginatedResponse[PublicJobResponse]:
        rows, total = self.job_repo.list_public_jobs(search=search, page=page, page_size=page_size)
        items = [
            PublicJobResponse(
                id=job.id,
                organization_name=org_name,
                title=job.title,
                department=job.department,
                location=job.location,
                work_mode=job.work_mode,
                employment_type=job.employment_type,
                experience_min_years=job.experience_min_years,
                experience_max_years=job.experience_max_years,
                salary_min=job.salary_min,
                salary_max=job.salary_max,
                currency=job.currency,
                description=job.description,
                responsibilities=job.responsibilities,
                qualifications=job.qualifications,
                application_instructions=job.application_instructions,
                published_at=job.published_at,
                closing_date=job.closing_date,
                requirements=[JobRequirementResponse.model_validate(r) for r in job.requirements],
            )
            for job, org_name in rows
        ]
        return PaginatedResponse.build(items=items, total=total, page=page, page_size=page_size)

    def get_public_job(self, job_id: str) -> PublicJobResponse:
        row = self.job_repo.get_public_job_by_id(job_id)
        if not row:
            raise NotFoundError("Published job not found.")
        job, org_name = row
        return PublicJobResponse(
            id=job.id,
            organization_name=org_name,
            title=job.title,
            department=job.department,
            location=job.location,
            work_mode=job.work_mode,
            employment_type=job.employment_type,
            experience_min_years=job.experience_min_years,
            experience_max_years=job.experience_max_years,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            currency=job.currency,
            description=job.description,
            responsibilities=job.responsibilities,
            qualifications=job.qualifications,
            application_instructions=job.application_instructions,
            published_at=job.published_at,
            closing_date=job.closing_date,
            requirements=[JobRequirementResponse.model_validate(r) for r in job.requirements],
        )
