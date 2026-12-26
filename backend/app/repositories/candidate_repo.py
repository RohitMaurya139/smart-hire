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
        location: str | None = None,
        min_experience: float | None = None,
        max_experience: float | None = None,
        skill: str | None = None,
        consent_only: bool = False,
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
        if location:
            filters.append(Candidate.location.ilike(f"%{location.strip()}%"))
        if min_experience is not None:
            filters.append(Candidate.total_experience_years >= min_experience)
        if max_experience is not None:
            filters.append(Candidate.total_experience_years <= max_experience)
        if consent_only:
            filters.append(Candidate.consent_given.is_(True))

        # Apply skill filter portably in Python (works identically on SQLite & PostgreSQL JSON)
        if skill and skill.strip():
            needle = skill.strip().lower()
            all_rows = list(
                self.db.scalars(
                    select(Candidate)
                    .options(selectinload(Candidate.applications).selectinload(Application.job))
                    .where(*filters)
                    .order_by(Candidate.created_at.desc())
                ).all()
            )
            matched = [
                c
                for c in all_rows
                if any(needle in s.lower() for s in (c.skills or []))
            ]
            total = len(matched)
            start = (page - 1) * page_size
            return matched[start : start + page_size], total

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
