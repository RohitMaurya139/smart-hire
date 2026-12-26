from __future__ import annotations

from datetime import datetime

from app.models.enums import (
    EmploymentType,
    JobStatus,
    RequirementCategory,
    RequirementImportance,
    WorkMode,
)
from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel, Field


class JobRequirementInput(BaseModel):
    category: RequirementCategory = RequirementCategory.SKILL
    label: str = Field(min_length=1, max_length=180)
    description: str | None = Field(default=None, max_length=1000)
    importance: RequirementImportance = RequirementImportance.REQUIRED
    weight: int = Field(default=5, ge=1, le=10)
    sort_order: int = Field(default=0, ge=0)


class JobRequirementResponse(ORMBaseSchema):
    id: str
    category: str
    label: str
    description: str | None = None
    importance: str
    weight: int
    sort_order: int


class JobCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    department: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=140)
    work_mode: WorkMode = WorkMode.HYBRID
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    experience_min_years: int | None = Field(default=None, ge=0, le=50)
    experience_max_years: int | None = Field(default=None, ge=0, le=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=8)
    description: str = Field(default="", max_length=12000)
    responsibilities: str | None = Field(default=None, max_length=10000)
    qualifications: str | None = Field(default=None, max_length=10000)
    application_instructions: str | None = Field(default=None, max_length=4000)
    status: JobStatus = JobStatus.DRAFT
    closing_date: datetime | None = None
    requirements: list[JobRequirementInput] = Field(default_factory=list)


class JobUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    department: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=140)
    work_mode: WorkMode | None = None
    employment_type: EmploymentType | None = None
    experience_min_years: int | None = Field(default=None, ge=0, le=50)
    experience_max_years: int | None = Field(default=None, ge=0, le=50)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=8)
    description: str | None = Field(default=None, max_length=12000)
    responsibilities: str | None = Field(default=None, max_length=10000)
    qualifications: str | None = Field(default=None, max_length=10000)
    application_instructions: str | None = Field(default=None, max_length=4000)
    closing_date: datetime | None = None
    requirements: list[JobRequirementInput] | None = None


class JobStatusUpdateRequest(BaseModel):
    status: JobStatus


class JobResponse(ORMBaseSchema):
    id: str
    organization_id: str
    title: str
    department: str | None = None
    location: str | None = None
    work_mode: str
    employment_type: str
    experience_min_years: int | None = None
    experience_max_years: int | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    currency: str
    description: str
    responsibilities: str | None = None
    qualifications: str | None = None
    application_instructions: str | None = None
    status: str
    revision: int
    published_at: datetime | None = None
    closing_date: datetime | None = None
    archived_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    requirements: list[JobRequirementResponse] = Field(default_factory=list)
    application_count: int = 0


class PublicJobResponse(BaseModel):
    id: str
    organization_name: str
    title: str
    department: str | None = None
    location: str | None = None
    work_mode: str
    employment_type: str
    experience_min_years: int | None = None
    experience_max_years: int | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    currency: str
    description: str
    responsibilities: str | None = None
    qualifications: str | None = None
    application_instructions: str | None = None
    published_at: datetime | None = None
    closing_date: datetime | None = None
    requirements: list[JobRequirementResponse] = Field(default_factory=list)
