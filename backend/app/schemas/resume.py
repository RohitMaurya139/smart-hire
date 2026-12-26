from __future__ import annotations

from datetime import datetime
from typing import Any

from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel


class ResumeFileResponse(ORMBaseSchema):
    id: str
    organization_id: str
    candidate_id: str
    original_filename: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    extracted_text: str | None = None
    processing_status: str
    processing_error: str | None = None
    parser_metadata: dict[str, Any]
    processed_at: datetime | None = None
    created_at: datetime


class CandidateSkillItem(ORMBaseSchema):
    id: str
    skill_name: str
    source_origin: str
    evidence_excerpt: str | None = None
    confidence: float | None = None


class CandidateExperienceItem(ORMBaseSchema):
    id: str
    company: str
    title: str
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool
    description: str | None = None
    source_origin: str
    evidence_excerpt: str | None = None


class CandidateEducationItem(ORMBaseSchema):
    id: str
    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    graduation_year: str | None = None
    source_origin: str
    evidence_excerpt: str | None = None


class ParsedProfileResponse(BaseModel):
    resume: ResumeFileResponse
    skills: list[CandidateSkillItem]
    experiences: list[CandidateExperienceItem]
    education: list[CandidateEducationItem]
    ai_extracted_snapshot: dict[str, Any] | None = None


class MatchingEvidenceResponse(ORMBaseSchema):
    id: str
    job_requirement_id: str | None = None
    requirement_label: str
    importance: str
    weight: int
    evidence_status: str
    evidence_excerpt: str | None = None
    source_reference: str | None = None
    confidence: float | None = None
    explanation: str


class MatchingRunResponse(ORMBaseSchema):
    id: str
    organization_id: str
    application_id: str
    job_id: str
    candidate_id: str
    ai_provider: str
    ai_model: str
    status: str
    coverage_percent: float
    criteria_snapshot: list[dict[str, Any]]
    summary: str
    uncertainty_notes: str
    prompt_version: str
    created_at: datetime
    evidence_items: list[MatchingEvidenceResponse]


class PublicApplyResponse(BaseModel):
    application_id: str
    candidate_id: str
    resume_id: str
    processing_status: str
    message: str
    autopilot_actions: list[str] = []


class BulkResumeItemResult(BaseModel):
    filename: str
    status: str
    resume_id: str | None = None
    candidate_id: str | None = None
    candidate_name: str | None = None
    application_id: str | None = None
    stage: str | None = None
    coverage_percent: float | None = None
    evidence_found: int = 0
    needs_verification: int = 0
    not_found: int = 0
    skills_count: int = 0
    error: str | None = None


class BulkUploadResponse(BaseModel):
    job_id: str
    job_title: str
    total_files: int
    succeeded: int
    needs_review: int
    failed: int
    items: list[BulkResumeItemResult]
