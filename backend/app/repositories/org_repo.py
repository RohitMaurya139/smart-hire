from __future__ import annotations

from app.models.entities import Invitation, Organization, OrganizationMember, User
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload


class OrgRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email.strip().lower()))

    def get_user_by_id(self, user_id: str) -> User | None:
        return self.db.scalar(select(User).where(User.id == user_id))

    def get_org_by_id(self, org_id: str) -> Organization | None:
        return self.db.scalar(select(Organization).where(Organization.id == org_id))

    def slug_exists(self, slug: str) -> bool:
        return (
            self.db.scalar(
                select(func.count()).select_from(Organization).where(Organization.slug == slug)
            )
            > 0
        )  # type: ignore[operator]

    def get_membership(self, user_id: str, org_id: str) -> OrganizationMember | None:
        return self.db.scalar(
            select(OrganizationMember)
            .options(joinedload(OrganizationMember.organization))
            .where(
                OrganizationMember.user_id == user_id,
                OrganizationMember.organization_id == org_id,
                OrganizationMember.is_active.is_(True),
            )
        )

    def list_memberships_for_user(self, user_id: str) -> list[OrganizationMember]:
        return list(
            self.db.scalars(
                select(OrganizationMember)
                .options(joinedload(OrganizationMember.organization))
                .where(
                    OrganizationMember.user_id == user_id,
                    OrganizationMember.is_active.is_(True),
                )
                .order_by(OrganizationMember.joined_at.asc())
            ).all()
        )

    def list_members(self, org_id: str) -> list[OrganizationMember]:
        return list(
            self.db.scalars(
                select(OrganizationMember)
                .options(joinedload(OrganizationMember.user))
                .where(OrganizationMember.organization_id == org_id)
                .order_by(OrganizationMember.joined_at.asc())
            ).all()
        )

    def get_member_by_id(self, org_id: str, member_id: str) -> OrganizationMember | None:
        return self.db.scalar(
            select(OrganizationMember)
            .options(joinedload(OrganizationMember.user))
            .where(
                OrganizationMember.organization_id == org_id,
                OrganizationMember.id == member_id,
            )
        )

    def count_active_owners(self, org_id: str) -> int:
        return (
            self.db.scalar(
                select(func.count())
                .select_from(OrganizationMember)
                .where(
                    OrganizationMember.organization_id == org_id,
                    OrganizationMember.role == "owner",
                    OrganizationMember.is_active.is_(True),
                )
            )
            or 0
        )

    def list_invitations(self, org_id: str) -> list[Invitation]:
        return list(
            self.db.scalars(
                select(Invitation)
                .where(Invitation.organization_id == org_id)
                .order_by(Invitation.created_at.desc())
            ).all()
        )
