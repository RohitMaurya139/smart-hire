from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import (
    AIRunStatus,
    ApplicationStage,
    EmploymentType,
    InvitationStatus,
    JobStatus,
    OrgRole,
    RequirementCategory,
    RequirementImportance,
    WorkMode,
)


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    auth_provider: Mapped[str] = mapped_column(String(32), default="local", nullable=False)
    google_sub: Mapped[str | None] = mapped_column(
        String(128), unique=True, index=True, nullable=True
    )
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_super_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    memberships: Mapped[list[OrganizationMember]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class Organization(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(180), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    size_band: Mapped[str | None] = mapped_column(String(60), nullable=True)
    default_timezone: Mapped[str] = mapped_column(
        String(64), default="Asia/Kolkata", nullable=False
    )
    default_currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, default=365, nullable=False)
    autopilot_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    email_sender_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    email_reply_to: Mapped[str | None] = mapped_column(String(255), nullable=True)
    custom_smtp_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    custom_smtp_host: Mapped[str | None] = mapped_column(String(255), nullable=True)
    custom_smtp_port: Mapped[int] = mapped_column(Integer, default=587, nullable=False)
    custom_smtp_username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    custom_smtp_password_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    custom_smtp_from_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    custom_smtp_use_tls: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    @property
    def custom_smtp_password_set(self) -> bool:
        return bool(self.custom_smtp_password_encrypted)

    members: Mapped[list[OrganizationMember]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
    )


class OrganizationMember(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "organization_members"
    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", name="uq_org_member_org_user"),
        Index("ix_org_member_org_role", "organization_id", "role"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    role: Mapped[str] = mapped_column(String(32), default=OrgRole.RECRUITER.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    organization: Mapped[Organization] = relationship(back_populates="members")
    user: Mapped[User] = relationship(back_populates="memberships")


class Invitation(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "invitations"
    __table_args__ = (Index("ix_invitations_org_status", "organization_id", "status"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default=OrgRole.RECRUITER.value, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    invited_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(32), default=InvitationStatus.PENDING.value, nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class Job(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "jobs"
    __table_args__ = (
        Index("ix_jobs_org_status_created", "organization_id", "status", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    created_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    department: Mapped[str | None] = mapped_column(String(120), nullable=True)
    location: Mapped[str | None] = mapped_column(String(140), nullable=True)
    work_mode: Mapped[str] = mapped_column(
        String(32), default=WorkMode.HYBRID.value, nullable=False
    )
    employment_type: Mapped[str] = mapped_column(
        String(32), default=EmploymentType.FULL_TIME.value, nullable=False
    )
    experience_min_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    experience_max_years: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    responsibilities: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualifications: Mapped[str | None] = mapped_column(Text, nullable=True)
    application_instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default=JobStatus.DRAFT.value, nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closing_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    embedding_vector: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)
    embedding_model: Mapped[str | None] = mapped_column(String(120), nullable=True)

    requirements: Mapped[list[JobRequirement]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobRequirement.sort_order",
    )
    applications: Mapped[list[Application]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
    )


class JobRequirement(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "job_requirements"
    __table_args__ = (
        CheckConstraint("weight >= 1 AND weight <= 10", name="ck_job_req_weight_range"),
        Index("ix_job_req_job_importance", "job_id", "importance", "sort_order"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(32), default=RequirementCategory.SKILL.value, nullable=False
    )
    label: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    importance: Mapped[str] = mapped_column(
        String(32), default=RequirementImportance.REQUIRED.value, nullable=False
    )
    weight: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    job: Mapped[Job] = relationship(back_populates="requirements")


class Candidate(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Tenant-owned candidate record.

    Explicitly excludes protected traits (age, gender, religion, caste, ethnicity,
    disability, marital status, photographs) to enforce responsible AI guardrails.
    """

    __tablename__ = "candidates"
    __table_args__ = (
        Index("ix_candidates_org_email", "organization_id", "email"),
        Index("ix_candidates_org_created", "organization_id", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    location: Mapped[str | None] = mapped_column(String(140), nullable=True)
    current_title: Mapped[str | None] = mapped_column(String(160), nullable=True)
    total_experience_years: Mapped[float | None] = mapped_column(Float, nullable=True)
    linkedin_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    portfolio_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    source: Mapped[str] = mapped_column(String(64), default="manual", nullable=False)
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    consent_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    ai_extracted_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    manually_edited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    embedding_vector: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)
    embedding_model: Mapped[str | None] = mapped_column(String(120), nullable=True)

    applications: Mapped[list[Application]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )


class Application(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("job_id", "candidate_id", name="uq_application_job_candidate"),
        Index("ix_applications_org_job_stage", "organization_id", "job_id", "stage"),
        Index("ix_applications_org_candidate", "organization_id", "candidate_id"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    stage: Mapped[str] = mapped_column(
        String(32), default=ApplicationStage.APPLIED.value, nullable=False
    )
    source: Mapped[str] = mapped_column(String(64), default="recruiter_added", nullable=False)
    cover_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    recruiter_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    decision_reason: Mapped[str | None] = mapped_column(String(500), nullable=True)
    stage_updated_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    stage_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    job: Mapped[Job] = relationship(back_populates="applications")
    candidate: Mapped[Candidate] = relationship(back_populates="applications")


class ActivityLog(Base, UUIDPrimaryKeyMixin):
    """Append-only audit trail. Never store passwords, tokens, or raw resume text in metadata."""

    __tablename__ = "activity_logs"
    __table_args__ = (
        Index("ix_activity_logs_org_entity", "organization_id", "entity_type", "entity_id"),
        Index("ix_activity_logs_org_created", "organization_id", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    actor_user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    meta: Mapped[dict[str, Any]] = mapped_column("metadata", JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class AIRun(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "ai_runs"
    __table_args__ = (
        Index("ix_ai_runs_org_task_created", "organization_id", "task_type", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    triggered_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    task_type: Mapped[str] = mapped_column(String(80), nullable=False)
    provider: Mapped[str] = mapped_column(String(40), nullable=False)
    model: Mapped[str] = mapped_column(String(120), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(40), default="v1", nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default=AIRunStatus.COMPLETED.value, nullable=False
    )
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    input_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_summary: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class ResumeFile(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "resume_files"
    __table_args__ = (
        Index("ix_resume_files_org_candidate", "organization_id", "candidate_id"),
        Index("ix_resume_files_org_status", "organization_id", "processing_status"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    uploaded_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    storage_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    processing_status: Mapped[str] = mapped_column(String(32), default="uploaded", nullable=False)
    processing_error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    parser_metadata: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class CandidateSkill(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "candidate_skills"
    __table_args__ = (Index("ix_cand_skills_org_cand", "organization_id", "candidate_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_name: Mapped[str] = mapped_column(String(140), nullable=False)
    proficiency: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_origin: Mapped[str] = mapped_column(String(32), default="ai_extracted", nullable=False)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)


class CandidateExperience(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "candidate_experiences"
    __table_args__ = (Index("ix_cand_exp_org_cand", "organization_id", "candidate_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    company: Mapped[str] = mapped_column(String(180), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    start_date: Mapped[str | None] = mapped_column(String(40), nullable=True)
    end_date: Mapped[str | None] = mapped_column(String(40), nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_origin: Mapped[str] = mapped_column(String(32), default="ai_extracted", nullable=False)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)


class CandidateEducation(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "candidate_education"
    __table_args__ = (Index("ix_cand_edu_org_cand", "organization_id", "candidate_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    institution: Mapped[str] = mapped_column(String(200), nullable=False)
    degree: Mapped[str | None] = mapped_column(String(140), nullable=True)
    field_of_study: Mapped[str | None] = mapped_column(String(140), nullable=True)
    graduation_year: Mapped[str | None] = mapped_column(String(20), nullable=True)
    source_origin: Mapped[str] = mapped_column(String(32), default="ai_extracted", nullable=False)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)


class MatchingRun(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "matching_runs"
    __table_args__ = (
        Index("ix_matching_runs_org_app", "organization_id", "application_id", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    candidate_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("candidates.id", ondelete="CASCADE"), index=True, nullable=False
    )
    ai_provider: Mapped[str] = mapped_column(String(40), default="mock", nullable=False)
    ai_model: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="completed", nullable=False)
    coverage_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    criteria_snapshot: Mapped[list[dict[str, Any]]] = mapped_column(
        JSON, default=list, nullable=False
    )
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    uncertainty_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(40), default="v1", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    evidence_items: Mapped[list[MatchingEvidence]] = relationship(
        back_populates="matching_run",
        cascade="all, delete-orphan",
    )


class MatchingEvidence(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "matching_evidence"
    __table_args__ = (Index("ix_matching_ev_run", "organization_id", "matching_run_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    matching_run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("matching_runs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_requirement_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("job_requirements.id", ondelete="SET NULL"), nullable=True
    )
    requirement_label: Mapped[str] = mapped_column(String(180), nullable=False)
    importance: Mapped[str] = mapped_column(String(32), default="required", nullable=False)
    weight: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    evidence_status: Mapped[str] = mapped_column(String(32), default="not_found", nullable=False)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)

    matching_run: Mapped[MatchingRun] = relationship(back_populates="evidence_items")


class Interview(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "interviews"
    __table_args__ = (
        Index("ix_interviews_org_app", "organization_id", "application_id"),
        Index("ix_interviews_org_status", "organization_id", "status"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), index=True, nullable=False
    )
    interviewer_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    round_name: Mapped[str] = mapped_column(
        String(120), default="Technical Round 1", nullable=False
    )
    interview_type: Mapped[str] = mapped_column(String(40), default="technical", nullable=False)
    scheduled_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=45, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), default="Asia/Kolkata", nullable=False)
    meeting_location: Mapped[str | None] = mapped_column(String(240), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="scheduled", nullable=False)
    invitation_draft: Mapped[str | None] = mapped_column(Text, nullable=True)

    questions: Mapped[list[InterviewQuestion]] = relationship(
        back_populates="interview",
        cascade="all, delete-orphan",
        order_by="InterviewQuestion.sort_order",
    )
    feedback_entries: Mapped[list[InterviewFeedback]] = relationship(
        back_populates="interview",
        cascade="all, delete-orphan",
    )


class InterviewQuestion(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "interview_questions"
    __table_args__ = (Index("ix_int_q_org_int", "organization_id", "interview_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    interview_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("interviews.id", ondelete="CASCADE"), index=True, nullable=False
    )
    category: Mapped[str] = mapped_column(String(32), default="technical", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), default="medium", nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_concepts: Mapped[str] = mapped_column(Text, default="", nullable=False)
    rubric_guidance: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_origin: Mapped[str] = mapped_column(String(32), default="ai_draft", nullable=False)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    interview: Mapped[Interview] = relationship(back_populates="questions")


class InterviewFeedback(Base, UUIDPrimaryKeyMixin):
    """Human interviewer evaluation — strictly separate from AI-generated drafts."""

    __tablename__ = "interview_feedback"
    __table_args__ = (Index("ix_int_fb_org_int", "organization_id", "interview_id"),)

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    interview_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("interviews.id", ondelete="CASCADE"), index=True, nullable=False
    )
    reviewer_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    rubric_scores: Mapped[dict[str, int]] = mapped_column(JSON, default=dict, nullable=False)
    strengths: Mapped[str] = mapped_column(Text, default="", nullable=False)
    concerns: Mapped[str] = mapped_column(Text, default="", nullable=False)
    recommendation: Mapped[str] = mapped_column(String(40), default="discuss", nullable=False)
    raw_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    interview: Mapped[Interview] = relationship(back_populates="feedback_entries")


class Communication(Base, UUIDPrimaryKeyMixin):
    """Human-approved candidate communication drafts (local sandbox/copy delivery only)."""

    __tablename__ = "communications"
    __table_args__ = (
        Index("ix_communications_org_app", "organization_id", "application_id"),
        Index("ix_communications_org_status", "organization_id", "status", "created_at"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), index=True, nullable=False
    )
    author_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    comm_type: Mapped[str] = mapped_column(
        String(48), default="follow_up", nullable=False
    )
    recipient_email: Mapped[str] = mapped_column(String(255), nullable=False)
    subject: Mapped[str] = mapped_column(String(240), nullable=False)
    body_draft: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False)
    source_origin: Mapped[str] = mapped_column(String(32), default="ai_draft", nullable=False)
    placeholders_to_verify: Mapped[list[str]] = mapped_column(
        JSON, default=list, nullable=False
    )
    approved_by_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_error: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class OnboardingRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Post-selection onboarding checklist and editable offer draft (Release 3 foundation)."""

    __tablename__ = "onboarding_records"
    __table_args__ = (
        UniqueConstraint("application_id", name="uq_onboarding_application"),
        Index("ix_onboarding_org_status", "organization_id", "status"),
    )

    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id", ondelete="CASCADE"), index=True, nullable=False
    )
    joining_date: Mapped[str | None] = mapped_column(String(20), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    checklist: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    offer_draft: Mapped[str] = mapped_column(Text, default="", nullable=False)
