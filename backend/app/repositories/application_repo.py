from __future__ import annotations

from app.models.entities import Application
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload


class ApplicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, org_id: str, app_id: str) -> Application | None:
        return self.db.scalar(
            select(Application)
            .options(joinedload(Application.job), joinedload(Application.candidate))
            .where(Application.organization_id == org_id, Application.id == app_id)
        )

    def get_by_job_and_candidate(
        self, org_id: str, job_id: str, candidate_id: str
    ) -> Application | None:
        return self.db.scalar(
            select(Application).where(
                Application.organization_id == org_id,
                Application.job_id == job_id,
                Application.candidate_id == candidate_id,
            )
        )

    def list_for_org(
        self,
        org_id: str,
        *,
        job_id: str | None = None,
        candidate_id: str | None = None,
        stage: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[Application], int]:
        filters = [Application.organization_id == org_id]
        if job_id:
            filters.append(Application.job_id == job_id)
        if candidate_id:
            filters.append(Application.candidate_id == candidate_id)
        if stage:
            filters.append(Application.stage == stage)

        total = self.db.scalar(select(func.count()).select_from(Application).where(*filters)) or 0
        items = list(
            self.db.scalars(
                select(Application)
                .options(joinedload(Application.job), joinedload(Application.candidate))
                .where(*filters)
                .order_by(Application.stage_updated_at.desc(), Application.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
        )
        return items, total
