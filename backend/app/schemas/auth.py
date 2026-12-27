from __future__ import annotations

import re
from datetime import datetime

from app.permissions.roles import ADMIN_ROLES
from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    organization_name: str = Field(min_length=2, max_length=180)
    industry: str | None = Field(default=None, max_length=120)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, value: str) -> str:
        if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
            raise ValueError("Password must include at least one letter and one number.")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserSummary(ORMBaseSchema):
    id: str
    email: str
    full_name: str
    auth_provider: str = "local"
    avatar_url: str | None = None
    is_active: bool
    last_login_at: datetime | None = None


class AuthConfigResponse(BaseModel):
    google_oauth_enabled: bool
    google_setup_doc: str = "docs/GOOGLE_OAUTH_SETUP.md"


class OnboardingOrganizationRequest(BaseModel):
    organization_name: str = Field(min_length=2, max_length=180)
    industry: str | None = Field(default=None, max_length=120)
    size_band: str | None = Field(default=None, max_length=60)


class OnboardingAcceptInviteRequest(BaseModel):
    invite_token: str = Field(min_length=10, max_length=256)


class OrganizationSummary(ORMBaseSchema):
    id: str
    name: str
    slug: str
    industry: str | None = None
    size_band: str | None = None
    default_timezone: str
    default_currency: str
    retention_days: int
    autopilot_enabled: bool = True
    email_sender_name: str | None = None
    email_reply_to: str | None = None
    custom_smtp_enabled: bool = False
    custom_smtp_host: str | None = None
    custom_smtp_port: int = 587
    custom_smtp_username: str | None = None
    custom_smtp_from_email: str | None = None
    custom_smtp_use_tls: bool = True
    custom_smtp_password_set: bool = False

    @classmethod
    def for_role(cls, org: object, role: str) -> OrganizationSummary:
        """Return org summary with custom SMTP configuration visible ONLY to Owner/Admin."""
        summary = cls.model_validate(org)
        if role not in ADMIN_ROLES:
            return summary.model_copy(
                update={
                    "custom_smtp_host": None,
                    "custom_smtp_port": 587,
                    "custom_smtp_username": None,
                    "custom_smtp_from_email": None,
                    "custom_smtp_use_tls": True,
                    "custom_smtp_password_set": False,
                }
            )
        return summary


class MembershipSummary(BaseModel):
    organization_id: str
    organization_name: str
    organization_slug: str
    role: str


class AuthContextResponse(BaseModel):
    user: UserSummary
    organization: OrganizationSummary
    role: str
    memberships: list[MembershipSummary]


class AuthTokenResponse(AuthContextResponse):
    access_token: str
    token_type: str = "bearer"
