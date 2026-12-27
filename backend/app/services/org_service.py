from __future__ import annotations

from datetime import timedelta

from app.core.crypto import encrypt_secret
from app.core.exceptions import BadRequestError, NotFoundError
from app.core.security import generate_invite_token
from app.db.base import utc_now
from app.models.entities import Invitation, Organization
from app.models.enums import OrgRole
from app.permissions.roles import ADMIN_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.org_repo import OrgRepository
from app.schemas.organization import (
    InvitationCreatedResponse,
    InvitationCreateRequest,
    InvitationResponse,
    MemberResponse,
    MemberRoleUpdateRequest,
    OrganizationUpdateRequest,
    TestEmailResponse,
)
from app.services.email_service import resolve_org_email_config, send_candidate_email
from sqlalchemy.orm import Session


class OrganizationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.org_repo = OrgRepository(db)
        self.audit_repo = AuditRepository(db)

    def get_current(self, org_id: str) -> Organization:
        org = self.org_repo.get_org_by_id(org_id)
        if not org:
            raise NotFoundError("Organization not found.")
        return org

    def update_current(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: OrganizationUpdateRequest,
    ) -> Organization:
        require_role(actor_role, ADMIN_ROLES)
        org = self.get_current(org_id)
        updates = payload.model_dump(exclude_unset=True)
        changed_fields: list[str] = []

        # Handle explicit password & optional-email clearing safely
        clear_password = bool(updates.pop("clear_custom_smtp_password", False))
        clear_reply_to = bool(updates.pop("clear_email_reply_to", False))
        clear_from_email = bool(updates.pop("clear_custom_smtp_from_email", False))
        raw_password = updates.pop("custom_smtp_password", None)

        for field, value in updates.items():
            if isinstance(value, str):
                cleaned = value.strip()
                if field in ("email_sender_name", "custom_smtp_host", "custom_smtp_username"):
                    setattr(org, field, cleaned or None)
                else:
                    setattr(org, field, cleaned)
            else:
                setattr(org, field, value)
            changed_fields.append(field)

        if clear_reply_to:
            org.email_reply_to = None
            changed_fields.append("email_reply_to")
        if clear_from_email:
            org.custom_smtp_from_email = None
            changed_fields.append("custom_smtp_from_email")

        if clear_password:
            org.custom_smtp_password_encrypted = None
            changed_fields.append("custom_smtp_password_cleared")
        elif isinstance(raw_password, str) and raw_password.strip():
            org.custom_smtp_password_encrypted = encrypt_secret(raw_password.strip())
            changed_fields.append("custom_smtp_password_updated")

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="organization",
            entity_id=org_id,
            action="organization_updated",
            metadata={"fields": sorted(set(changed_fields))},
        )
        self.db.commit()
        self.db.refresh(org)
        return org

    def send_test_email(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        to_email: str,
    ) -> TestEmailResponse:
        require_role(actor_role, ADMIN_ROLES)
        org = self.get_current(org_id)
        resolved = resolve_org_email_config(org)
        result = send_candidate_email(
            to_email=to_email,
            subject=f"Test Email from {resolved.from_name}",
            body_text=(
                f"Hello,\n\n"
                f"This is a test email from your SmartHire workspace ({org.name}).\n"
                f"Sender mode: {resolved.mode}\n"
                f"Display name: {resolved.from_name}\n"
                f"Reply-To: {resolved.reply_to or 'Not set'}\n\n"
                "If you received this message, your workspace email configuration is working."
            ),
            organization=org,
        )
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="organization",
            entity_id=org_id,
            action="email_test_sent" if result.ok else "email_test_failed",
            metadata={"mode": result.mode, "status": result.status},
        )
        self.db.commit()
        return TestEmailResponse(
            ok=result.ok,
            status=result.status,
            mode=result.mode,
            from_name=resolved.from_name,
            from_email=resolved.from_email,
            reply_to=resolved.reply_to,
            error_summary=result.error_summary,
        )

    def list_members(self, org_id: str) -> list[MemberResponse]:
        members = self.org_repo.list_members(org_id)
        return [
            MemberResponse(
                id=m.id,
                user_id=m.user_id,
                email=m.user.email,
                full_name=m.user.full_name,
                role=m.role,
                is_active=m.is_active,
                joined_at=m.joined_at,
            )
            for m in members
        ]

    def update_member_role(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        member_id: str,
        payload: MemberRoleUpdateRequest,
    ) -> MemberResponse:
        require_role(actor_role, ADMIN_ROLES)
        member = self.org_repo.get_member_by_id(org_id, member_id)
        if not member:
            raise NotFoundError("Team member not found.")

        if member.role == OrgRole.OWNER.value and payload.role != OrgRole.OWNER:
            if self.org_repo.count_active_owners(org_id) <= 1:
                raise BadRequestError(
                    "Cannot change role of the last active organization owner.",
                    code="LAST_OWNER_PROTECTED",
                )

        previous_role = member.role
        member.role = payload.role.value
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="organization_member",
            entity_id=member.id,
            action="member_role_updated",
            metadata={"from": previous_role, "to": member.role},
        )
        self.db.commit()
        self.db.refresh(member)
        return MemberResponse(
            id=member.id,
            user_id=member.user_id,
            email=member.user.email,
            full_name=member.user.full_name,
            role=member.role,
            is_active=member.is_active,
            joined_at=member.joined_at,
        )

    def list_invitations(self, *, org_id: str, actor_role: str) -> list[InvitationResponse]:
        require_role(actor_role, ADMIN_ROLES)
        invites = self.org_repo.list_invitations(org_id)
        return [InvitationResponse.model_validate(inv) for inv in invites]

    def create_invitation(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        payload: InvitationCreateRequest,
    ) -> InvitationCreatedResponse:
        require_role(actor_role, ADMIN_ROLES)
        raw_token, token_hash = generate_invite_token()
        invite = Invitation(
            organization_id=org_id,
            email=payload.email,
            role=payload.role.value,
            token_hash=token_hash,
            invited_by_id=actor_user_id,
            expires_at=utc_now() + timedelta(days=7),
        )
        self.db.add(invite)
        self.db.flush()
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="invitation",
            entity_id=invite.id,
            action="member_invited",
            metadata={"role": invite.role},
        )
        self.db.commit()
        self.db.refresh(invite)
        return InvitationCreatedResponse(
            **InvitationResponse.model_validate(invite).model_dump(),
            dev_invite_token=raw_token,
        )

    def deactivate_member(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        member_id: str,
    ) -> MemberResponse:
        require_role(actor_role, ADMIN_ROLES)
        member = self.org_repo.get_member_by_id(org_id, member_id)
        if not member:
            raise NotFoundError("Team member not found.")
        if member.user_id == actor_user_id:
            raise BadRequestError(
                "You cannot deactivate your own active membership.",
                code="SELF_DEACTIVATION_BLOCKED",
            )
        if member.role == OrgRole.OWNER.value and member.is_active:
            if self.org_repo.count_active_owners(org_id) <= 1:
                raise BadRequestError(
                    "Cannot deactivate the last active organization owner.",
                    code="LAST_OWNER_PROTECTED",
                )
        member.is_active = False
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="organization_member",
            entity_id=member.id,
            action="member_deactivated",
            metadata={"role": member.role},
        )
        self.db.commit()
        self.db.refresh(member)
        return MemberResponse(
            id=member.id,
            user_id=member.user_id,
            email=member.user.email,
            full_name=member.user.full_name,
            role=member.role,
            is_active=member.is_active,
            joined_at=member.joined_at,
        )

    def reactivate_member(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        member_id: str,
    ) -> MemberResponse:
        require_role(actor_role, ADMIN_ROLES)
        member = self.org_repo.get_member_by_id(org_id, member_id)
        if not member:
            raise NotFoundError("Team member not found.")
        member.is_active = True
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="organization_member",
            entity_id=member.id,
            action="member_reactivated",
            metadata={"role": member.role},
        )
        self.db.commit()
        self.db.refresh(member)
        return MemberResponse(
            id=member.id,
            user_id=member.user_id,
            email=member.user.email,
            full_name=member.user.full_name,
            role=member.role,
            is_active=member.is_active,
            joined_at=member.joined_at,
        )

    def revoke_invitation(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        invite_id: str,
    ) -> InvitationResponse:
        require_role(actor_role, ADMIN_ROLES)
        from sqlalchemy import select

        inv = self.db.scalar(
            select(Invitation).where(
                Invitation.organization_id == org_id,
                Invitation.id == invite_id,
            )
        )
        if not inv:
            raise NotFoundError("Invitation not found.")
        inv.status = "revoked"
        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="invitation",
            entity_id=inv.id,
            action="invitation_revoked",
            metadata={"role": inv.role},
        )
        self.db.commit()
        self.db.refresh(inv)
        return InvitationResponse.model_validate(inv)
