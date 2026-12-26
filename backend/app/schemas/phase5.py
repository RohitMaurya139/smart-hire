from __future__ import annotations

from datetime import datetime
from typing import Any

from app.models.enums import OnboardingStatus
from pydantic import BaseModel, Field


class ChecklistItem(BaseModel):
    id: str
    label: str = Field(min_length=1, max_length=200)
    completed: bool = False


class OnboardingCreateRequest(BaseModel):
    application_id: str
    joining_date: str | None = Field(default=None, max_length=20)
    offer_draft: str = Field(default="", max_length=5000)


class OnboardingUpdateRequest(BaseModel):
    joining_date: str | None = Field(default=None, max_length=20)
    status: OnboardingStatus | None = None
    checklist: list[ChecklistItem] | None = None
    offer_draft: str | None = Field(default=None, max_length=5000)


class OnboardingResponse(BaseModel):
    id: str
    organization_id: str
    application_id: str
    candidate_name: str
    job_title: str
    joining_date: str | None = None
    status: str
    checklist: list[dict[str, Any]] = Field(default_factory=list)
    offer_draft: str
    created_at: datetime
    updated_at: datetime
