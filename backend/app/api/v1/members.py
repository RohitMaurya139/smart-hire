from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.organization import (
    InvitationCreatedResponse,
    InvitationCreateRequest,
    InvitationResponse,
    MemberResponse,
    MemberRoleUpdateRequest,
)
from app.services.org_service import OrganizationService
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/members", tags=["Team Members"])


@router.get("", response_model=list[MemberResponse])
def list_members(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[MemberResponse]:
    return OrganizationService(db).list_members(ctx.organization.id)


@router.patch("/{member_id}/role", response_model=MemberResponse)
def update_member_role(
    member_id: str,
    payload: MemberRoleUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> MemberResponse:
    return OrganizationService(db).update_member_role(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        member_id=member_id,
        payload=payload,
    )


@router.get("/invitations", response_model=list[InvitationResponse])
def list_invitations(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> list[InvitationResponse]:
    return OrganizationService(db).list_invitations(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
    )


@router.post(
    "/invitations",
    response_model=InvitationCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_invitation(
    payload: InvitationCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InvitationCreatedResponse:
    return OrganizationService(db).create_invitation(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.delete("/{member_id}", response_model=MemberResponse)
def deactivate_member(
    member_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> MemberResponse:
    return OrganizationService(db).deactivate_member(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        member_id=member_id,
    )


@router.post("/{member_id}/reactivate", response_model=MemberResponse)
def reactivate_member(
    member_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> MemberResponse:
    return OrganizationService(db).reactivate_member(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        member_id=member_id,
    )


@router.post("/invitations/{invite_id}/revoke", response_model=InvitationResponse)
def revoke_invitation(
    invite_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> InvitationResponse:
    return OrganizationService(db).revoke_invitation(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        invite_id=invite_id,
    )
