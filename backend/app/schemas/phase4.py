from __future__ import annotations

from datetime import datetime
from typing import Literal

from app.models.enums import CommunicationType
from pydantic import BaseModel, Field


class CommunicationDraftRequest(BaseModel):
    application_id: str
    comm_type: CommunicationType = CommunicationType.FOLLOW_UP
    tone: Literal["professional", "warm", "formal"] = "professional"
    custom_notes: str = Field(default="", max_length=1500)
    interview_id: str | None = None


class CommunicationUpdateRequest(BaseModel):
    subject: str | None = Field(default=None, min_length=3, max_length=240)
    body_draft: str | None = Field(default=None, min_length=10, max_length=6000)


class CommunicationMarkSentRequest(BaseModel):
    delivery_mode: Literal["sent_sandbox", "copied"] = "sent_sandbox"


class CommunicationResponse(BaseModel):
    id: str
    organization_id: str
    application_id: str
    job_title: str
    candidate_name: str
    recipient_email: str
    comm_type: str
    subject: str
    body_draft: str
    status: str
    source_origin: str
    placeholders_to_verify: list[str] = Field(default_factory=list)
    approved_by_id: str | None = None
    approved_at: datetime | None = None
    sent_at: datetime | None = None
    delivery_error: str | None = None
    created_at: datetime


class EmailConfigStatusResponse(BaseModel):
    email_backend: str
    mode: str = "sandbox"  # "custom_smtp" | "platform_smtp" | "sandbox"
    smtp_configured: bool
    from_email: str | None = None
    from_name: str = "SmartHire"
    reply_to: str | None = None
