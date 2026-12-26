from __future__ import annotations

import urllib.parse

from app.api.deps import CurrentContext, get_current_context, get_onboarding_user
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.db.session import get_db
from app.models.entities import User
from app.schemas.auth import (
    AuthConfigResponse,
    AuthContextResponse,
    AuthTokenResponse,
    LoginRequest,
    OnboardingAcceptInviteRequest,
    OnboardingOrganizationRequest,
    RegisterRequest,
    UserSummary,
)
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService
from app.services.google_oauth_service import GoogleOAuthService
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get("/config", response_model=AuthConfigResponse)
def get_auth_config() -> AuthConfigResponse:
    """Expose non-secret auth capabilities so the UI renders honest OAuth controls."""
    settings = get_settings()
    return AuthConfigResponse(google_oauth_enabled=settings.google_oauth_enabled)


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    return AuthService(db).register(payload)


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    return AuthService(db).login(payload)


@router.get("/google/start")
def google_oauth_start(db: Session = Depends(get_db)) -> RedirectResponse:
    settings = get_settings()
    frontend_login = f"{settings.frontend_url.rstrip('/')}/login"
    try:
        auth_url = GoogleOAuthService(db, settings=settings).build_authorization_url()
        return RedirectResponse(url=auth_url, status_code=status.HTTP_302_FOUND)
    except AppError:
        return RedirectResponse(
            url=f"{frontend_login}?error=google_not_configured",
            status_code=status.HTTP_302_FOUND,
        )


@router.get("/google/callback")
def google_oauth_callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    settings = get_settings()
    frontend_base = settings.frontend_url.rstrip("/")

    if error or not code or not state:
        reason = urllib.parse.quote(error or "oauth_cancelled")
        return RedirectResponse(
            url=f"{frontend_base}/login?error={reason}",
            status_code=status.HTTP_302_FOUND,
        )
    try:
        token, next_path = GoogleOAuthService(db, settings=settings).handle_callback(
            code=code,
            state=state,
        )
    except AppError:
        return RedirectResponse(
            url=f"{frontend_base}/login?error=google_auth_failed",
            status_code=status.HTTP_302_FOUND,
        )

    # Deliver session token via URL fragment (#) so it is NOT sent in HTTP Referer/server logs
    fragment = urllib.parse.urlencode({"token": token, "next": next_path})
    return RedirectResponse(
        url=f"{frontend_base}/auth/callback#{fragment}",
        status_code=status.HTTP_302_FOUND,
    )


@router.get("/onboarding/me", response_model=UserSummary)
def get_onboarding_profile(user: User = Depends(get_onboarding_user)) -> UserSummary:
    return UserSummary.model_validate(user)


@router.post(
    "/onboarding/organization",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def onboarding_create_organization(
    payload: OnboardingOrganizationRequest,
    user: User = Depends(get_onboarding_user),
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    return GoogleOAuthService(db).complete_onboarding_create_org(user=user, payload=payload)


@router.post("/onboarding/accept-invite", response_model=AuthTokenResponse)
def onboarding_accept_invite(
    payload: OnboardingAcceptInviteRequest,
    user: User = Depends(get_onboarding_user),
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    return GoogleOAuthService(db).complete_onboarding_accept_invite(user=user, payload=payload)


@router.get("/me", response_model=AuthContextResponse)
def get_me(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> AuthContextResponse:
    return AuthService(db).build_context(
        user=ctx.user,
        organization=ctx.organization,
        role=ctx.role,
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> MessageResponse:
    AuthService(db).logout(org_id=ctx.organization.id, user_id=ctx.user.id)
    return MessageResponse(message="Signed out successfully.")
