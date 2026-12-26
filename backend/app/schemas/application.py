from __future__ import annotations

from datetime import datetime

from app.models.enums import ApplicationStage
from pydantic import BaseModel, Field


class ApplicationCreateRequest(BaseModel):
    job_id: str
    candidate_id: str
    source: str = Field(default="recruiter_added", max_length=64)
    cover_note: str | None = Field(default=None, max_length=4000)


class ApplicationStageUpdateRequest(BaseModel):
    stage: ApplicationStage
    decision_reason: str | None = Field(default=None, max_length=500)


class ApplicationNotesUpdateRequest(BaseModel):
    recruiter_notes: str = Field(default="", max_length=5000)


class ApplicationResponse(BaseModel):
    id: str
    organization_id: str
    job_id: str
    job_title: str
    candidate_id: str
    candidate_name: str
    candidate_email: str
    candidate_title: str | None = None
    candidate_location: str | None = None
    stage: str
    source: str
    cover_note: str | None = None
    recruiter_notes: str | None = None
    decision_reason: str | None = None
    stage_updated_at: datetime
    created_at: datetime
    updated_at: datetime
    autopilot_actions: list[str] = Field(default_factory=list)
