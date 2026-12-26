from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime

from app.core.config import get_settings
from app.db.base import utc_now
from app.models.enums import ApplicationStage
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.analytics_repo import AnalyticsRepository
from app.repositories.audit_repo import AuditRepository
from app.schemas.analytics import (
    ActivityLogResponse,
    AIUsageSummary,
    AnalyticsOverviewResponse,
    DailyApplicationPoint,
    DetailedAnalyticsResponse,
    JobPipelineSummary,
    ProviderUsageItem,
    StageCount,
    StageTimeMetric,
    TaskUsageItem,
)
from sqlalchemy.orm import Session


def _ensure_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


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

    def get_detailed(
        self,
        *,
        org_id: str,
        actor_role: str,
        days: int = 14,
    ) -> DetailedAnalyticsResponse:
        require_role(actor_role, RECRUITING_ROLES)
        safe_days = max(7, min(days, 90))
        apps = self.analytics_repo.get_applications_for_metrics(org_id)
        total_apps = len(apps)
        now = utc_now()

        by_stage_durations: dict[str, list[float]] = defaultdict(list)
        stage_counts: dict[str, int] = defaultdict(int)
        time_to_hire_days: list[float] = []

        for app in apps:
            stage_counts[app.stage] += 1
            if app.stage_updated_at:
                upd = _ensure_utc(app.stage_updated_at)
                age_days = max(0.0, (now - upd).total_seconds() / 86400.0)
                by_stage_durations[app.stage].append(age_days)
                if app.stage == ApplicationStage.SELECTED.value and app.created_at:
                    created = _ensure_utc(app.created_at)
                    time_to_hire_days.append(max(0.0, (upd - created).total_seconds() / 86400.0))

        funnel = [
            StageTimeMetric(
                stage=stage.value,
                count=stage_counts.get(stage.value, 0),
                conversion_pct=(
                    round((stage_counts.get(stage.value, 0) / total_apps) * 100.0, 1)
                    if total_apps > 0
                    else 0.0
                ),
                avg_days_in_stage=(
                    round(
                        sum(by_stage_durations[stage.value]) / len(by_stage_durations[stage.value]),
                        1,
                    )
                    if by_stage_durations[stage.value]
                    else None
                ),
            )
            for stage in ApplicationStage
        ]

        daily_pairs = self.analytics_repo.get_daily_application_counts(org_id, days=safe_days)
        top_jobs_rows = self.analytics_repo.get_top_jobs(org_id, limit=10)

        ai_runs = self.analytics_repo.get_ai_runs_for_org(org_id)
        prov_map: dict[str, dict[str, int]] = defaultdict(
            lambda: {"runs": 0, "input_tokens": 0, "output_tokens": 0}
        )
        task_map: dict[str, int] = defaultdict(int)
        completed_runs = 0
        failed_runs = 0
        total_in = 0
        total_out = 0

        for run in ai_runs:
            if run.status == "completed":
                completed_runs += 1
            elif run.status == "failed":
                failed_runs += 1
            in_tok = run.input_tokens or 0
            out_tok = run.output_tokens or 0
            total_in += in_tok
            total_out += out_tok
            prov_map[run.provider]["runs"] += 1
            prov_map[run.provider]["input_tokens"] += in_tok
            prov_map[run.provider]["output_tokens"] += out_tok
            task_map[run.task_type] += 1

        return DetailedAnalyticsResponse(
            total_applications=total_apps,
            selected_count=stage_counts.get(ApplicationStage.SELECTED.value, 0),
            avg_time_to_hire_days=(
                round(sum(time_to_hire_days) / len(time_to_hire_days), 1)
                if time_to_hire_days
                else None
            ),
            funnel=funnel,
            applications_by_date=[DailyApplicationPoint(date=d, count=c) for d, c in daily_pairs],
            applications_by_job=[
                JobPipelineSummary(
                    job_id=job_id,
                    title=title,
                    status=status,
                    department=dept,
                    application_count=app_count,
                )
                for job_id, title, status, dept, app_count in top_jobs_rows
            ],
            ai_usage=AIUsageSummary(
                total_runs=len(ai_runs),
                completed_runs=completed_runs,
                failed_runs=failed_runs,
                total_input_tokens=total_in,
                total_output_tokens=total_out,
                by_provider=[
                    ProviderUsageItem(
                        provider=p,
                        runs=vals["runs"],
                        input_tokens=vals["input_tokens"],
                        output_tokens=vals["output_tokens"],
                    )
                    for p, vals in sorted(prov_map.items())
                ],
                by_task=[
                    TaskUsageItem(task_type=t, runs=cnt)
                    for t, cnt in sorted(task_map.items(), key=lambda x: x[1], reverse=True)
                ],
            ),
        )
