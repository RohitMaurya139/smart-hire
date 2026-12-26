from __future__ import annotations

from app.models.entities import Application, Candidate, Job
from app.models.enums import ApplicationStage, JobStatus
from sqlalchemy import func, select
from sqlalchemy.orm import Session


class AnalyticsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_overview_counts(self, org_id: str) -> dict[str, int]:
        total_jobs = (
            self.db.scalar(
                select(func.count()).select_from(Job).where(Job.organization_id == org_id)
            )
            or 0
        )
        active_jobs = (
            self.db.scalar(
                select(func.count())
                .select_from(Job)
                .where(Job.organization_id == org_id, Job.status == JobStatus.PUBLISHED.value)
            )
            or 0
        )
        draft_jobs = (
            self.db.scalar(
                select(func.count())
                .select_from(Job)
                .where(Job.organization_id == org_id, Job.status == JobStatus.DRAFT.value)
            )
            or 0
        )
        total_candidates = (
            self.db.scalar(
                select(func.count())
                .select_from(Candidate)
                .where(Candidate.organization_id == org_id)
            )
            or 0
        )
        total_applications = (
            self.db.scalar(
                select(func.count())
                .select_from(Application)
                .where(Application.organization_id == org_id)
            )
            or 0
        )
        return {
            "total_jobs": total_jobs,
            "active_jobs": active_jobs,
            "draft_jobs": draft_jobs,
            "total_candidates": total_candidates,
            "total_applications": total_applications,
        }

    def get_stage_breakdown(self, org_id: str) -> list[tuple[str, int]]:
        rows = self.db.execute(
            select(Application.stage, func.count(Application.id))
            .where(Application.organization_id == org_id)
            .group_by(Application.stage)
        ).all()
        counts = {stage: count for stage, count in rows}
        return [(s.value, counts.get(s.value, 0)) for s in ApplicationStage]

    def get_top_jobs(
        self, org_id: str, limit: int = 6
    ) -> list[tuple[str, str, str, str | None, int]]:
        rows = self.db.execute(
            select(
                Job.id,
                Job.title,
                Job.status,
                Job.department,
                func.count(Application.id).label("app_count"),
            )
            .outerjoin(
                Application,
                (Application.job_id == Job.id) & (Application.organization_id == org_id),
            )
            .where(Job.organization_id == org_id)
            .group_by(Job.id, Job.title, Job.status, Job.department)
            .order_by(func.count(Application.id).desc(), Job.created_at.desc())
            .limit(limit)
        ).all()
        return [(r[0], r[1], r[2], r[3], r[4]) for r in rows]
