from __future__ import annotations

from app.models.entities import Application, Candidate
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload


class CandidateRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, org_id: str, candidate_id: str) -> Candidate | None:
        return self.db.scalar(
            select(Candidate)
            .options(selectinload(Candidate.applications).selectinload(Application.job))
            .where(Candidate.organization_id == org_id, Candidate.id == candidate_id)
        )

    def get_by_email(self, org_id: str, email: str) -> Candidate | None:
        return self.db.scalar(
            select(Candidate).where(
                Candidate.organization_id == org_id,
                Candidate.email == email.strip().lower(),
            )
        )

    def list_for_org(
        self,
        org_id: str,
        *,
        search: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Candidate], int]:
        filters = [Candidate.organization_id == org_id]
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(
                    Candidate.full_name.ilike(term),
                    Candidate.email.ilike(term),
                    Candidate.current_title.ilike(term),
                    Candidate.location.ilike(term),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(Candidate).where(*filters)) or 0
        items = list(
            self.db.scalars(
                select(Candidate)
                .options(selectinload(Candidate.applications).selectinload(Application.job))
                .where(*filters)
                .order_by(Candidate.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
        )
        return items, total
