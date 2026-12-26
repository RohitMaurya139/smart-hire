from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.phase5 import (
    OnboardingCreateRequest,
    OnboardingResponse,
    OnboardingUpdateRequest,
)
from app.services.onboarding_service import OnboardingService
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/onboarding-records", tags=["Onboarding"])


@router.get("", response_model=list[OnboardingResponse])
def list_onboarding_records(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[OnboardingResponse]:
    return OnboardingService(db).list_records(org_id=ctx.organization.id, actor_role=ctx.role)


@router.post("", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
def create_onboarding_record(
    payload: OnboardingCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> OnboardingResponse:
    return OnboardingService(db).create_record(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.patch("/{record_id}", response_model=OnboardingResponse)
def update_onboarding_record(
    record_id: str,
    payload: OnboardingUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> OnboardingResponse:
    return OnboardingService(db).update_record(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        record_id=record_id,
        payload=payload,
    )
