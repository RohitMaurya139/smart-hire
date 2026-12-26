from __future__ import annotations

import urllib.parse
from dataclasses import dataclass
from datetime import UTC

import httpx
from app.core.config import Settings, get_settings
from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_oauth_state_token,
    create_onboarding_token,
    hash_invite_token,
    verify_oauth_state_token,
)
from app.db.base import utc_now
from app.models.entities import Invitation, Organization, OrganizationMember, User
from app.models.enums import InvitationStatus, OrgRole
from app.repositories.audit_repo import AuditRepository
from app.repositories.org_repo import OrgRepository
from app.schemas.auth import (
    AuthTokenResponse,
    OnboardingAcceptInviteRequest,
    OnboardingOrganizationRequest,
)
from app.services.auth_service import AuthService
from sqlalchemy import select
from sqlalchemy.orm import Session

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://openidconnect.googleapis.com/v1/userinfo"


@dataclass(frozen=True)
class GoogleUserProfile:
    sub: str
    email: str
    email_verified: bool
    name: str
    picture: str | None = None


class GoogleOAuthService:
    """Real Google OAuth 2.0 Authorization Code flow with CSRF state verification."""

    def __init__(
        self,
        db: Session,
        *,
        settings: Settings | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.db = db
        self.settings = settings or get_settings()
        self.http_client = http_client
        self.org_repo = OrgRepository(db)
        self.audit_repo = AuditRepository(db)
        self.auth_service = AuthService(db)

    def build_authorization_url(self) -> str:
        if not self.settings.google_oauth_enabled:
            raise BadRequestError(
                "Google OAuth is not configured. See docs/GOOGLE_OAUTH_SETUP.md.",
                code="GOOGLE_NOT_CONFIGURED",
            )
        state = create_oauth_state_token()
        params = {
            "client_id": self.settings.google_client_id,
            "redirect_uri": self.settings.google_redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        }
        return f"{GOOGLE_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"

    def exchange_code_for_profile(self, code: str) -> GoogleUserProfile:
        token_payload = {
            "code": code,
            "client_id": self.settings.google_client_id,
            "client_secret": self.settings.google_client_secret,
            "redirect_uri": self.settings.google_redirect_uri,
            "grant_type": "authorization_code",
        }
        try:
            if self.http_client is not None:
                tok_res = self.http_client.post(GOOGLE_TOKEN_ENDPOINT, data=token_payload)
            else:
                with httpx.Client(timeout=15.0) as client:
                    tok_res = client.post(GOOGLE_TOKEN_ENDPOINT, data=token_payload)
        except httpx.RequestError as exc:
            raise UnauthorizedError(
                "Unable to contact Google authentication servers.",
                code="GOOGLE_TOKEN_ERROR",
            ) from exc

        if tok_res.status_code != 200:
            raise UnauthorizedError(
                "Google rejected the authorization code. Please try signing in again.",
                code="GOOGLE_TOKEN_EXCHANGE_FAILED",
            )

        google_access_token = tok_res.json().get("access_token")
        if not google_access_token:
            raise UnauthorizedError("Missing access token from Google.", code="GOOGLE_TOKEN_ERROR")

        headers = {"Authorization": f"Bearer {google_access_token}"}
        try:
            if self.http_client is not None:
                info_res = self.http_client.get(GOOGLE_USERINFO_ENDPOINT, headers=headers)
            else:
                with httpx.Client(timeout=15.0) as client:
                    info_res = client.get(GOOGLE_USERINFO_ENDPOINT, headers=headers)
        except httpx.RequestError as exc:
            raise UnauthorizedError(
                "Unable to verify Google profile.",
                code="GOOGLE_USERINFO_ERROR",
            ) from exc

        if info_res.status_code != 200:
            raise UnauthorizedError(
                "Failed to fetch verified Google profile.",
                code="GOOGLE_USERINFO_ERROR",
            )
        info = info_res.json()
        email = str(info.get("email", "")).strip().lower()
        sub = str(info.get("sub", "")).strip()
        email_verified = bool(info.get("email_verified", False))
        name = str(info.get("name", "")).strip() or email.split("@")[0]
        picture = str(info.get("picture")) if info.get("picture") else None

        if not email or not sub or not email_verified:
            raise UnauthorizedError(
                "Google account must have a verified email address.",
                code="GOOGLE_EMAIL_UNVERIFIED",
            )
        return GoogleUserProfile(
            sub=sub,
            email=email,
            email_verified=email_verified,
            name=name,
            picture=picture,
        )

    def handle_callback(self, *, code: str, state: str) -> tuple[str, str]:
        """Verify state, upsert user, return `(redirect_token, next_path)`."""
        if not verify_oauth_state_token(state):
            raise UnauthorizedError(
                "Invalid or expired OAuth state. Please restart sign-in.",
                code="OAUTH_STATE_INVALID",
            )

        profile = self.exchange_code_for_profile(code)
        user = self.db.scalar(select(User).where(User.google_sub == profile.sub))
        if user is None:
            user = self.org_repo.get_user_by_email(profile.email)

        if user is None:
            user = User(
                email=profile.email,
                full_name=profile.name,
                password_hash=None,
                auth_provider="google",
                google_sub=profile.sub,
                avatar_url=profile.picture,
                last_login_at=utc_now(),
            )
            self.db.add(user)
            self.db.flush()
        else:
            if not user.is_active:
                raise UnauthorizedError("Account is disabled.", code="ACCOUNT_INACTIVE")
            if user.google_sub is None:
                user.google_sub = profile.sub
            if not user.avatar_url and profile.picture:
                user.avatar_url = profile.picture
            user.last_login_at = utc_now()

        memberships = self.org_repo.list_memberships_for_user(user.id)
        if memberships:
            primary = memberships[0]
            self.audit_repo.log(
                organization_id=primary.organization_id,
                actor_user_id=user.id,
                entity_type="user",
                entity_id=user.id,
                action="google_login_succeeded",
                metadata={},
            )
            self.db.commit()
            token = create_access_token(
                user_id=user.id,
                org_id=primary.organization_id,
                role=primary.role,
            )
            return token, "/dashboard"

        self.db.commit()
        token = create_onboarding_token(user_id=user.id)
        return token, "/onboarding"

    def complete_onboarding_create_org(
        self,
        *,
        user: User,
        payload: OnboardingOrganizationRequest,
    ) -> AuthTokenResponse:
        org = Organization(
            name=payload.organization_name.strip(),
            slug=self.auth_service._unique_slug(payload.organization_name),
            industry=payload.industry.strip() if payload.industry else None,
            size_band=payload.size_band.strip() if payload.size_band else None,
        )
        self.db.add(org)
        self.db.flush()

        membership = OrganizationMember(
            organization_id=org.id,
            user_id=user.id,
            role=OrgRole.OWNER.value,
        )
        self.db.add(membership)
        self.audit_repo.log(
            organization_id=org.id,
            actor_user_id=user.id,
            entity_type="organization",
            entity_id=org.id,
            action="workspace_created_via_onboarding",
            metadata={"slug": org.slug, "auth_provider": user.auth_provider},
        )
        self.db.commit()
        self.db.refresh(org)

        token = create_access_token(user_id=user.id, org_id=org.id, role=OrgRole.OWNER.value)
        ctx = self.auth_service.build_context(
            user=user,
            organization=org,
            role=OrgRole.OWNER.value,
        )
        return AuthTokenResponse(access_token=token, **ctx.model_dump())

    def complete_onboarding_accept_invite(
        self,
        *,
        user: User,
        payload: OnboardingAcceptInviteRequest,
    ) -> AuthTokenResponse:
        digest = hash_invite_token(payload.invite_token)
        invite = self.db.scalar(
            select(Invitation).where(
                Invitation.token_hash == digest,
                Invitation.status == InvitationStatus.PENDING.value,
            )
        )
        if not invite:
            raise BadRequestError(
                "Invitation token is invalid or has already been used.",
                code="INVITE_INVALID",
            )
        expires = invite.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        if expires < utc_now():
            invite.status = InvitationStatus.EXPIRED.value
            self.db.commit()
            raise BadRequestError("This invitation has expired.", code="INVITE_EXPIRED")

        if invite.email.strip().lower() != user.email.strip().lower():
            raise BadRequestError(
                "This invitation was issued for a different email address.",
                code="INVITE_EMAIL_MISMATCH",
            )

        org = self.org_repo.get_org_by_id(invite.organization_id)
        if not org or not org.is_active:
            raise BadRequestError("Target workspace is unavailable.", code="ORG_UNAVAILABLE")

        existing = self.org_repo.get_membership(user.id, org.id)
        if not existing:
            self.db.add(
                OrganizationMember(
                    organization_id=org.id,
                    user_id=user.id,
                    role=invite.role,
                )
            )
        invite.status = InvitationStatus.ACCEPTED.value
        invite.accepted_at = utc_now()
        self.audit_repo.log(
            organization_id=org.id,
            actor_user_id=user.id,
            entity_type="invitation",
            entity_id=invite.id,
            action="invitation_accepted",
            metadata={"role": invite.role},
        )
        self.db.commit()

        token = create_access_token(user_id=user.id, org_id=org.id, role=invite.role)
        ctx = self.auth_service.build_context(user=user, organization=org, role=invite.role)
        return AuthTokenResponse(access_token=token, **ctx.model_dump())
