from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.phase4 import (
    CommunicationDraftRequest,
    CommunicationMarkSentRequest,
    CommunicationResponse,
    CommunicationUpdateRequest,
    EmailConfigStatusResponse,
)
from app.services.communication_service import CommunicationService
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/communications", tags=["Candidate Communications"])


@router.get("/email-config", response_model=EmailConfigStatusResponse)
def get_email_config(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> EmailConfigStatusResponse:
    """Return active email backend status (sandbox vs smtp) without exposing credentials."""
    return CommunicationService(db).get_email_config_status(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
    )


@router.get("", response_model=list[CommunicationResponse])
def list_communications(
    application_id: str | None = None,
    comm_status: str | None = None,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[CommunicationResponse]:
    return CommunicationService(db).list_communications(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        application_id=application_id,
        status=comm_status,
    )


@router.post("/draft", response_model=CommunicationResponse, status_code=status.HTTP_201_CREATED)
def draft_communication(
    payload: CommunicationDraftRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CommunicationResponse:
    return CommunicationService(db).draft_communication(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.patch("/{comm_id}", response_model=CommunicationResponse)
def update_communication(
    comm_id: str,
    payload: CommunicationUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CommunicationResponse:
    return CommunicationService(db).update_draft(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        comm_id=comm_id,
        payload=payload,
    )


@router.post("/{comm_id}/approve", response_model=CommunicationResponse)
def approve_communication(
    comm_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CommunicationResponse:
    return CommunicationService(db).approve(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        comm_id=comm_id,
    )


@router.post("/{comm_id}/send", response_model=CommunicationResponse)
def send_communication(
    comm_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CommunicationResponse:
    """One-click send for human-approved communications via configured SMTP or sandbox."""
    return CommunicationService(db).send_approved(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        comm_id=comm_id,
    )


@router.post("/{comm_id}/mark-sent", response_model=CommunicationResponse)
def mark_communication_sent(
    comm_id: str,
    payload: CommunicationMarkSentRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CommunicationResponse:
    return CommunicationService(db).mark_sent(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        comm_id=comm_id,
        payload=payload,
    )


@router.delete("/{comm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_communication(
    comm_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> Response:
    CommunicationService(db).delete(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        comm_id=comm_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
