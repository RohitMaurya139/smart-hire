from __future__ import annotations

from typing import Any

from app.models.entities import ActivityLog
from sqlalchemy import func, select
from sqlalchemy.orm import Session


class AuditRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def log(
        self,
        *,
        organization_id: str,
        actor_user_id: str | None,
        entity_type: str,
        entity_id: str,
        action: str,
        metadata: dict[str, Any] | None = None,
    ) -> ActivityLog:
        entry = ActivityLog(
            organization_id=organization_id,
            actor_user_id=actor_user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            meta=metadata or {},
        )
        self.db.add(entry)
        return entry

    def list_for_org(
        self,
        organization_id: str,
        *,
        page: int = 1,
        page_size: int = 20,
        entity_type: str | None = None,
    ) -> tuple[list[ActivityLog], int]:
        stmt = select(ActivityLog).where(ActivityLog.organization_id == organization_id)
        count_stmt = (
            select(func.count())
            .select_from(ActivityLog)
            .where(ActivityLog.organization_id == organization_id)
        )
        if entity_type:
            stmt = stmt.where(ActivityLog.entity_type == entity_type)
            count_stmt = count_stmt.where(ActivityLog.entity_type == entity_type)

        total = self.db.scalar(count_stmt) or 0
        items = list(
            self.db.scalars(
                stmt.order_by(ActivityLog.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            ).all()
        )
        return items, total
