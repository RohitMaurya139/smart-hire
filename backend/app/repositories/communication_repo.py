from __future__ import annotations

from app.models.entities import Communication
from sqlalchemy import select
from sqlalchemy.orm import Session


class CommunicationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, organization_id: str, comm_id: str) -> Communication | None:
        return self.db.scalar(
            select(Communication)
            .execution_options(populate_existing=True)
            .where(
                Communication.organization_id == organization_id,
                Communication.id == comm_id,
            )
        )

    def list_for_org(
        self,
        organization_id: str,
        *,
        application_id: str | None = None,
        status: str | None = None,
    ) -> list[Communication]:
        stmt = select(Communication).where(Communication.organization_id == organization_id)
        if application_id:
            stmt = stmt.where(Communication.application_id == application_id)
        if status:
            stmt = stmt.where(Communication.status == status)
        return list(self.db.scalars(stmt.order_by(Communication.created_at.desc())).all())

    def add(self, comm: Communication) -> Communication:
        self.db.add(comm)
        self.db.flush()
        return comm

    def delete(self, comm: Communication) -> None:
        self.db.delete(comm)
        self.db.flush()
