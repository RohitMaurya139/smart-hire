from __future__ import annotations

from dataclasses import dataclass

import jwt
from app.core.exceptions import UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.entities import Organization, User
from app.repositories.org_repo import OrgRepository
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class CurrentContext:
    user: User
    organization: Organization
    role: str


def get_current_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> CurrentContext:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Missing Bearer authentication token.")

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError("Authentication token has expired.", code="TOKEN_EXPIRED") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Invalid authentication token.", code="TOKEN_INVALID") from exc

    user_id = payload.get("sub")
    org_id = payload.get("org_id")
    if not isinstance(user_id, str) or not isinstance(org_id, str):
        raise UnauthorizedError("Malformed authentication token.", code="TOKEN_INVALID")

    repo = OrgRepository(db)
    user = repo.get_user_by_id(user_id)
    if not user or not user.is_active:
        raise UnauthorizedError("Account is inactive or not found.", code="ACCOUNT_INACTIVE")

    # Always verify active membership server-side; never trust JWT role claim blindly.
    membership = repo.get_membership(user_id, org_id)
    if not membership or not membership.organization.is_active:
        raise UnauthorizedError(
            "No active access to this workspace.", code="WORKSPACE_ACCESS_DENIED"
        )

    return CurrentContext(
        user=user,
        organization=membership.organization,
        role=membership.role,
    )


def get_onboarding_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Authenticate a verified user during first-time workspace onboarding."""
    if not credentials or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Missing Bearer authentication token.")
    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedError(
            "Session expired. Please sign in again.",
            code="TOKEN_EXPIRED",
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedError("Invalid authentication token.", code="TOKEN_INVALID") from exc

    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        raise UnauthorizedError("Malformed authentication token.", code="TOKEN_INVALID")

    user = OrgRepository(db).get_user_by_id(user_id)
    if not user or not user.is_active:
        raise UnauthorizedError("Account is inactive or not found.", code="ACCOUNT_INACTIVE")
    return user
