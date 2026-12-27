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
    email_sender_name: str | None = Field(default=None, max_length=120)
    email_reply_to: EmailStr | None = None
    clear_email_reply_to: bool = False
    custom_smtp_enabled: bool | None = None
    custom_smtp_host: str | None = Field(default=None, max_length=255)
    custom_smtp_port: int | None = Field(default=None, ge=1, le=65535)
    custom_smtp_username: str | None = Field(default=None, max_length=255)
    custom_smtp_password: str | None = Field(default=None, max_length=512)
    clear_custom_smtp_password: bool = False
    custom_smtp_from_email: EmailStr | None = None
    clear_custom_smtp_from_email: bool = False
    custom_smtp_use_tls: bool | None = None

    @field_validator("email_reply_to", "custom_smtp_from_email", mode="before")
    @classmethod
    def empty_str_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("email_reply_to", "custom_smtp_from_email")
    @classmethod
    def normalize_optional_email(cls, value: str | None) -> str | None:
        return value.strip().lower() if value else None


class TestEmailRequest(BaseModel):
    to_email: EmailStr

    @field_validator("to_email")
    @classmethod
    def normalize_to_email(cls, value: str) -> str:
        return value.strip().lower()


class TestEmailResponse(BaseModel):
    ok: bool
    status: str
    mode: str
    from_name: str
    from_email: str | None = None
    reply_to: str | None = None
    error_summary: str | None = None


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
