from __future__ import annotations

import re

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.base import utc_now
from app.models.entities import Organization, OrganizationMember, User
from app.models.enums import OrgRole
from app.repositories.audit_repo import AuditRepository
from app.repositories.org_repo import OrgRepository
from app.schemas.auth import (
    AuthContextResponse,
    AuthTokenResponse,
    LoginRequest,
    MembershipSummary,
    OrganizationSummary,
    RegisterRequest,
    UserSummary,
)
from sqlalchemy.orm import Session


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return slug[:80] or "workspace"


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.org_repo = OrgRepository(db)
        self.audit_repo = AuditRepository(db)

    def _unique_slug(self, name: str) -> str:
        base = _slugify(name)
        candidate = base
        counter = 2
        while self.org_repo.slug_exists(candidate):
            candidate = f"{base}-{counter}"
            counter += 1
        return candidate

    def build_context(
        self,
        *,
        user: User,
        organization: Organization,
        role: str,
    ) -> AuthContextResponse:
        memberships = self.org_repo.list_memberships_for_user(user.id)
        return AuthContextResponse(
            user=UserSummary.model_validate(user),
            organization=OrganizationSummary.model_validate(organization),
            role=role,
            memberships=[
                MembershipSummary(
                    organization_id=m.organization_id,
                    organization_name=m.organization.name,
                    organization_slug=m.organization.slug,
                    role=m.role,
                )
                for m in memberships
            ],
        )

    def register(self, payload: RegisterRequest) -> AuthTokenResponse:
        if self.org_repo.get_user_by_email(payload.email):
            raise ConflictError("An account with this email already exists.", code="EMAIL_EXISTS")

        user = User(
            email=payload.email,
            full_name=payload.full_name.strip(),
            password_hash=hash_password(payload.password),
            last_login_at=utc_now(),
        )
        org = Organization(
            name=payload.organization_name.strip(),
            slug=self._unique_slug(payload.organization_name),
            industry=payload.industry.strip() if payload.industry else None,
        )
        self.db.add(user)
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
            action="workspace_created",
            metadata={"slug": org.slug},
        )
        self.db.commit()
        self.db.refresh(user)
        self.db.refresh(org)

        token = create_access_token(user_id=user.id, org_id=org.id, role=OrgRole.OWNER.value)
        ctx = self.build_context(user=user, organization=org, role=OrgRole.OWNER.value)
        return AuthTokenResponse(access_token=token, **ctx.model_dump())

    def login(self, payload: LoginRequest) -> AuthTokenResponse:
        user = self.org_repo.get_user_by_email(payload.email)
        if (
            not user
            or not user.is_active
            or not verify_password(payload.password, user.password_hash)
        ):
            raise UnauthorizedError("Invalid email or password.", code="INVALID_CREDENTIALS")

        memberships = self.org_repo.list_memberships_for_user(user.id)
        if not memberships:
            raise UnauthorizedError("No active organization workspace found.", code="NO_WORKSPACE")

        primary = memberships[0]
        user.last_login_at = utc_now()
        self.audit_repo.log(
            organization_id=primary.organization_id,
            actor_user_id=user.id,
            entity_type="user",
            entity_id=user.id,
            action="user_logged_in",
            metadata={},
        )
        self.db.commit()
        self.db.refresh(user)

        token = create_access_token(
            user_id=user.id,
            org_id=primary.organization_id,
            role=primary.role,
        )
        ctx = self.build_context(user=user, organization=primary.organization, role=primary.role)
        return AuthTokenResponse(access_token=token, **ctx.model_dump())

    def logout(self, *, org_id: str, user_id: str) -> None:
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=user_id,
            entity_type="user",
            entity_id=user_id,
            action="user_logged_out",
            metadata={},
        )
        self.db.commit()
