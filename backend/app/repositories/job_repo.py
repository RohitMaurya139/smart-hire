from __future__ import annotations

from app.models.entities import Application, Job, Organization
from app.models.enums import JobStatus
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload


class JobRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, org_id: str, job_id: str) -> Job | None:
        return self.db.scalar(
            select(Job)
            .options(selectinload(Job.requirements))
            .where(Job.organization_id == org_id, Job.id == job_id)
        )

    def list_for_org(
        self,
        org_id: str,
        *,
        status: str | None = None,
        department: str | None = None,
        work_mode: str | None = None,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[tuple[Job, int]], int]:
        filters = [Job.organization_id == org_id]
        if status:
            filters.append(Job.status == status)
        if department:
            filters.append(Job.department.ilike(f"%{department.strip()}%"))
        if work_mode:
            filters.append(Job.work_mode == work_mode)
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(Job.title.ilike(term), Job.department.ilike(term), Job.location.ilike(term))
            )

        total = self.db.scalar(select(func.count()).select_from(Job).where(*filters)) or 0
        jobs = list(
            self.db.scalars(
                select(Job)
                .options(selectinload(Job.requirements))
                .where(*filters)
                .order_by(Job.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
        )
        counts = self._application_counts_for_jobs(org_id, [j.id for j in jobs])
        return [(job, counts.get(job.id, 0)) for job in jobs], total

    def _application_counts_for_jobs(self, org_id: str, job_ids: list[str]) -> dict[str, int]:
        if not job_ids:
            return {}
        rows = self.db.execute(
            select(Application.job_id, func.count(Application.id))
            .where(Application.organization_id == org_id, Application.job_id.in_(job_ids))
            .group_by(Application.job_id)
        ).all()
        return {job_id: count for job_id, count in rows}

    def get_application_count(self, org_id: str, job_id: str) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(Application)
                .where(Application.organization_id == org_id, Application.job_id == job_id)
            )
            or 0
        )

    def list_public_jobs(
        self,
        *,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[tuple[Job, str]], int]:
        filters = [Job.status == JobStatus.PUBLISHED.value]
        if search:
            term = f"%{search.strip()}%"
            filters.append(or_(Job.title.ilike(term), Job.location.ilike(term)))

        total = self.db.scalar(select(func.count()).select_from(Job).where(*filters)) or 0
        rows = self.db.execute(
            select(Job, Organization.name)
            .join(Organization, Organization.id == Job.organization_id)
            .options(selectinload(Job.requirements))
            .where(*filters)
            .order_by(Job.published_at.desc(), Job.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
        return [(row[0], row[1]) for row in rows], total

    def get_public_job_by_id(self, job_id: str) -> tuple[Job, str] | None:
        row = self.db.execute(
            select(Job, Organization.name)
            .join(Organization, Organization.id == Job.organization_id)
            .options(selectinload(Job.requirements))
            .where(Job.id == job_id, Job.status == JobStatus.PUBLISHED.value)
        ).first()
        if not row:
            return None
        return row[0], row[1]
