from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.phase3 import (
    AssistantChatRequest,
    AssistantChatResponse,
    CandidateCompareRow,
    DraftJobRequest,
    DraftJobResponse,
)
from app.services.assistant_service import AssistantService
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

router = APIRouter(prefix="/assistant", tags=["AI Recruiter Assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
def chat_with_assistant(
    payload: AssistantChatRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> AssistantChatResponse:
    return AssistantService(db).chat(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        message=payload.message,
    )


@router.post("/draft-job", response_model=DraftJobResponse)
def draft_job_description(
    payload: DraftJobRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> DraftJobResponse:
    return AssistantService(db).draft_job(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.get("/compare", response_model=list[CandidateCompareRow])
def compare_candidates(
    job_id: str = Query(...),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[CandidateCompareRow]:
    return AssistantService(db).compare_candidates(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        job_id=job_id,
    )
