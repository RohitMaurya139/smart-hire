from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.phase3 import (
    GenerateQuestionsRequest,
    InterviewCreateRequest,
    InterviewFeedbackCreateRequest,
    InterviewResponse,
    InterviewStatusUpdateRequest,
    InterviewUpdateRequest,
    QuestionUpdateRequest,
)
from app.services.interview_service import InterviewService
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/interviews", tags=["Interviews & AI Prep"])


@router.get("", response_model=list[InterviewResponse])
def list_interviews(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[InterviewResponse]:
    return InterviewService(db).list_interviews(org_id=ctx.organization.id)


@router.post("", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
def create_interview(
    payload: InterviewCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).create_interview(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.get("/{interview_id}", response_model=InterviewResponse)
def get_interview(
    interview_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).get_interview(
        org_id=ctx.organization.id,
        interview_id=interview_id,
    )


@router.patch("/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: str,
    payload: InterviewUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).update_interview(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        interview_id=interview_id,
        payload=payload,
    )


@router.patch("/{interview_id}/status", response_model=InterviewResponse)
def update_interview_status(
    interview_id: str,
    payload: InterviewStatusUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).update_status(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        interview_id=interview_id,
        payload=payload,
    )


@router.post("/{interview_id}/generate-questions", response_model=InterviewResponse)
def generate_interview_questions(
    interview_id: str,
    payload: GenerateQuestionsRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).generate_questions(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        interview_id=interview_id,
        payload=payload,
    )


@router.patch("/{interview_id}/questions/{question_id}", response_model=InterviewResponse)
def update_interview_question(
    interview_id: str,
    question_id: str,
    payload: QuestionUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).update_question(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        interview_id=interview_id,
        question_id=question_id,
        payload=payload,
    )


@router.post("/{interview_id}/feedback", response_model=InterviewResponse)
def submit_interview_feedback(
    interview_id: str,
    payload: InterviewFeedbackCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InterviewResponse:
    return InterviewService(db).submit_feedback(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        interview_id=interview_id,
        payload=payload,
    )
