from __future__ import annotations

from datetime import datetime
from typing import Any

from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel


class ActivityLogResponse(ORMBaseSchema):
    id: str
    organization_id: str
    actor_user_id: str | None = None
    entity_type: str
    entity_id: str
    action: str
    meta: dict[str, Any]
    created_at: datetime


class StageCount(BaseModel):
    stage: str
    count: int


class JobPipelineSummary(BaseModel):
    job_id: str
    title: str
    status: str
    department: str | None = None
    application_count: int


class AnalyticsOverviewResponse(BaseModel):
    total_jobs: int
    active_jobs: int
    draft_jobs: int
    total_candidates: int
    total_applications: int
    interviews_stage_count: int
    selected_count: int
    stage_breakdown: list[StageCount]
    top_jobs: list[JobPipelineSummary]
    recent_activity: list[ActivityLogResponse]
    ai_provider_mode: str
