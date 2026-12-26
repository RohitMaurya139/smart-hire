from __future__ import annotations

from datetime import datetime
from typing import Any

from app.models.enums import InterviewStatus, QuestionCategory, QuestionDifficulty
from app.schemas.common import ORMBaseSchema
from pydantic import BaseModel, Field


class InterviewCreateRequest(BaseModel):
    application_id: str
    round_name: str = Field(default="Technical Round 1", min_length=2, max_length=120)
    interview_type: QuestionCategory = QuestionCategory.TECHNICAL
    scheduled_start: datetime | None = None
    duration_minutes: int = Field(default=45, ge=15, le=240)
    timezone: str = Field(default="Asia/Kolkata", max_length=64)
    meeting_location: str | None = Field(default=None, max_length=240)


class InterviewStatusUpdateRequest(BaseModel):
    status: InterviewStatus


class InterviewUpdateRequest(BaseModel):
    round_name: str | None = Field(default=None, min_length=2, max_length=120)
    scheduled_start: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=15, le=240)
    timezone: str | None = Field(default=None, max_length=64)
    meeting_location: str | None = Field(default=None, max_length=240)
    status: InterviewStatus | None = None


class GenerateQuestionsRequest(BaseModel):
    difficulty: QuestionDifficulty = QuestionDifficulty.MEDIUM
    count: int = Field(default=4, ge=1, le=8)


class QuestionUpdateRequest(BaseModel):
    question_text: str | None = Field(default=None, min_length=5, max_length=2000)
    rubric_guidance: str | None = Field(default=None, max_length=1000)
    is_approved: bool | None = None


class InterviewQuestionResponse(ORMBaseSchema):
    id: str
    category: str
    difficulty: str
    question_text: str
    expected_concepts: str
    rubric_guidance: str
    source_origin: str
    is_approved: bool
    sort_order: int


class InterviewFeedbackCreateRequest(BaseModel):
    rubric_scores: dict[str, int] = Field(default_factory=dict)
    strengths: str = Field(default="", max_length=3000)
    concerns: str = Field(default="", max_length=3000)
    recommendation: str = Field(default="discuss", max_length=40)
    raw_notes: str = Field(default="", max_length=5000)


class InterviewFeedbackResponse(ORMBaseSchema):
    id: str
    reviewer_id: str | None = None
    rubric_scores: dict[str, int]
    strengths: str
    concerns: str
    recommendation: str
    raw_notes: str
    submitted_at: datetime


class InterviewResponse(BaseModel):
    id: str
    organization_id: str
    application_id: str
    job_title: str
    candidate_name: str
    round_name: str
    interview_type: str
    scheduled_start: datetime | None = None
    duration_minutes: int
    timezone: str
    meeting_location: str | None = None
    status: str
    invitation_draft: str | None = None
    created_at: datetime
    questions: list[InterviewQuestionResponse] = Field(default_factory=list)
    feedback_entries: list[InterviewFeedbackResponse] = Field(default_factory=list)


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=2000)


class AssistantChatResponse(BaseModel):
    reply: str
    tools_used: list[str]
    agent_steps: list[dict[str, Any]] = Field(default_factory=list)
    graph_engine: str = "langgraph"
    provider: str
    model: str
    requires_confirmation: bool = False
    pending_action: dict[str, Any] | None = None


class DraftJobRequest(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    notes: str = Field(default="", max_length=3000)
    skills_hint: list[str] = Field(default_factory=list)


class DraftJobResponse(BaseModel):
    title: str
    description: str
    responsibilities: str
    qualifications: str
    requirements: list[dict[str, Any]]
    inclusive_language_notes: list[str]
    provider: str
    model: str


class CandidateCompareRow(BaseModel):
    application_id: str
    candidate_id: str
    candidate_name: str
    stage: str
    coverage_percent: float | None = None
    evidence_summary: dict[str, str]
