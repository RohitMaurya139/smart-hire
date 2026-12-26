from __future__ import annotations

from collections.abc import Iterable

from app.core.exceptions import ForbiddenError
from app.models.enums import OrgRole

ADMIN_ROLES: frozenset[str] = frozenset({OrgRole.OWNER.value, OrgRole.ADMIN.value})
RECRUITING_ROLES: frozenset[str] = frozenset(
    {OrgRole.OWNER.value, OrgRole.ADMIN.value, OrgRole.RECRUITER.value}
)
ALL_ORG_ROLES: frozenset[str] = frozenset(r.value for r in OrgRole)


def require_role(actual_role: str, allowed_roles: Iterable[str]) -> None:
    if actual_role not in set(allowed_roles):
        raise ForbiddenError(
            f"Role '{actual_role}' does not have permission for this action.",
            code="ROLE_FORBIDDEN",
        )
