from __future__ import annotations

from datetime import datetime

from app.models.enums import OrgRole
from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel, EmailStr, Field, field_validator


class OrganizationUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    industry: str | None = Field(default=None, max_length=120)
    size_band: str | None = Field(default=None, max_length=60)
    default_timezone: str | None = Field(default=None, max_length=64)
    default_currency: str | None = Field(default=None, max_length=8)
    retention_days: int | None = Field(default=None, ge=30, le=3650)
    autopilot_enabled: bool | None = None


class MemberResponse(BaseModel):
    id: str
    user_id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    joined_at: datetime


class MemberRoleUpdateRequest(BaseModel):
    role: OrgRole


class InvitationCreateRequest(BaseModel):
    email: EmailStr
    role: OrgRole = OrgRole.RECRUITER

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class InvitationResponse(ORMBaseSchema):
    id: str
    email: str
    role: str
    status: str
    expires_at: datetime
    created_at: datetime


class InvitationCreatedResponse(InvitationResponse):
    dev_invite_token: str
    note: str = (
        "Email delivery is simulated in local development. Share this token safely for testing."
    )
