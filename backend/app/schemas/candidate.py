from __future__ import annotations

from datetime import datetime

from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel, EmailStr, Field, field_validator


class CandidateCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=140)
    current_title: str | None = Field(default=None, max_length=160)
    total_experience_years: float | None = Field(default=None, ge=0, le=60)
    linkedin_url: str | None = Field(default=None, max_length=300)
    portfolio_url: str | None = Field(default=None, max_length=300)
    summary: str | None = Field(default=None, max_length=4000)
    skills: list[str] = Field(default_factory=list)
    source: str = Field(default="manual", max_length=64)
    consent_given: bool = False
    job_id: str | None = Field(
        default=None,
        description="Optional job ID to immediately create an application for.",
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("skills")
    @classmethod
    def clean_skills(cls, value: list[str]) -> list[str]:
        seen: set[str] = set()
        cleaned: list[str] = []
        for item in value:
            s = item.strip()
            if s and s.lower() not in seen:
                seen.add(s.lower())
                cleaned.append(s)
        return cleaned


class CandidateUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=180)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=140)
    current_title: str | None = Field(default=None, max_length=160)
    total_experience_years: float | None = Field(default=None, ge=0, le=60)
    linkedin_url: str | None = Field(default=None, max_length=300)
    portfolio_url: str | None = Field(default=None, max_length=300)
    summary: str | None = Field(default=None, max_length=4000)
    skills: list[str] | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str | None) -> str | None:
        return value.strip().lower() if value else value


class CandidateApplicationBrief(BaseModel):
    id: str
    job_id: str
    job_title: str
    stage: str
    stage_updated_at: datetime


class CandidateResponse(ORMBaseSchema):
    id: str
    organization_id: str
    full_name: str
    email: str
    phone: str | None = None
    location: str | None = None
    current_title: str | None = None
    total_experience_years: float | None = None
    linkedin_url: str | None = None
    portfolio_url: str | None = None
    summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    source: str
    consent_given: bool
    consent_at: datetime | None = None
    manually_edited: bool
    created_at: datetime
    updated_at: datetime
    applications: list[CandidateApplicationBrief] = Field(default_factory=list)
