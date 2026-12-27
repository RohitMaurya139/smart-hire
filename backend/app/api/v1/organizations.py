from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.auth import OrganizationSummary
from app.schemas.organization import (
    OrganizationUpdateRequest,
    TestEmailRequest,
    TestEmailResponse,
)
from app.services.org_service import OrganizationService
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("/current", response_model=OrganizationSummary)
def get_current_organization(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> OrganizationSummary:
    org = OrganizationService(db).get_current(ctx.organization.id)
    return OrganizationSummary.for_role(org, ctx.role)


@router.patch("/current", response_model=OrganizationSummary)
def update_current_organization(
    payload: OrganizationUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> OrganizationSummary:
    org = OrganizationService(db).update_current(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )
    return OrganizationSummary.for_role(org, ctx.role)


@router.post("/current/email/test", response_model=TestEmailResponse)
def send_workspace_test_email(
    payload: TestEmailRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> TestEmailResponse:
    """Send a test email using the workspace's resolved email sender settings (Owner/Admin)."""
    return OrganizationService(db).send_test_email(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        to_email=payload.to_email,
    )
