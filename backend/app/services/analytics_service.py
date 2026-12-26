from __future__ import annotations

from app.core.config import get_settings
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.analytics_repo import AnalyticsRepository
from app.repositories.audit_repo import AuditRepository
from app.schemas.analytics import (
    ActivityLogResponse,
    AnalyticsOverviewResponse,
    JobPipelineSummary,
    StageCount,
)
from sqlalchemy.orm import Session


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.analytics_repo = AnalyticsRepository(db)
        self.audit_repo = AuditRepository(db)

    def get_overview(self, *, org_id: str, actor_role: str) -> AnalyticsOverviewResponse:
        require_role(actor_role, RECRUITING_ROLES)
        counts = self.analytics_repo.get_overview_counts(org_id)
        stages = self.analytics_repo.get_stage_breakdown(org_id)
        stage_map = dict(stages)
        top_jobs_rows = self.analytics_repo.get_top_jobs(org_id)
        recent_logs, _ = self.audit_repo.list_for_org(org_id, page=1, page_size=8)
        settings = get_settings()

        return AnalyticsOverviewResponse(
            total_jobs=counts["total_jobs"],
            active_jobs=counts["active_jobs"],
            draft_jobs=counts["draft_jobs"],
            total_candidates=counts["total_candidates"],
            total_applications=counts["total_applications"],
            interviews_stage_count=stage_map.get("interview", 0),
            selected_count=stage_map.get("selected", 0),
            stage_breakdown=[StageCount(stage=stage, count=count) for stage, count in stages],
            top_jobs=[
                JobPipelineSummary(
                    job_id=job_id,
                    title=title,
                    status=status,
                    department=dept,
                    application_count=app_count,
                )
                for job_id, title, status, dept, app_count in top_jobs_rows
            ],
            recent_activity=[ActivityLogResponse.model_validate(entry) for entry in recent_logs],
            ai_provider_mode=settings.ai_provider,
        )
