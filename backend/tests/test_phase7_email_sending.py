from __future__ import annotations

import smtplib
from unittest.mock import MagicMock, patch

from app.core.config import Settings
from app.core.crypto import decrypt_secret, encrypt_secret
from app.services.email_service import send_candidate_email
from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_email_service_sandbox_smtp_success_and_auth_failure() -> None:
    # 1. Default sandbox never touches SMTP
    sandbox_res = send_candidate_email(
        to_email="cand@example.com",
        subject="Hello",
        body_text="Sandbox message",
        settings=Settings(email_backend="sandbox"),
    )
    assert sandbox_res.ok is True
    assert sandbox_res.status == "sent_sandbox"

    # 2. SMTP success calls starttls, login, send_message
    smtp_cfg = Settings(
        email_backend="smtp",
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        smtp_username="hr@example.com",
        smtp_password="fake-app-password-secret",
        smtp_from_email="hr@example.com",
        smtp_use_tls=True,
    )
    fake_server = MagicMock()
    with patch("app.services.email_service.smtplib.SMTP") as smtp_cls:
        smtp_cls.return_value.__enter__.return_value = fake_server
        ok_res = send_candidate_email(
            to_email="cand@example.com",
            subject="Interview Invite",
            body_text="See you Tuesday!",
            settings=smtp_cfg,
        )
    assert ok_res.ok is True
    assert ok_res.status == "sent"
    fake_server.starttls.assert_called_once()
    fake_server.login.assert_called_once_with("hr@example.com", "fake-app-password-secret")
    fake_server.send_message.assert_called_once()

    # 3. SMTP auth failure never leaks password in error_summary
    with patch("app.services.email_service.smtplib.SMTP") as smtp_cls:
        smtp_cls.return_value.__enter__.return_value.login.side_effect = (
            smtplib.SMTPAuthenticationError(535, b"Bad creds")
        )
        fail_res = send_candidate_email(
            to_email="cand@example.com",
            subject="Test",
            body_text="Body",
            settings=smtp_cfg,
        )
    assert fail_res.ok is False
    assert fail_res.status == "failed"
    assert fail_res.error_summary is not None
    assert "fake-app-password-secret" not in fail_res.error_summary


def test_send_endpoint_approval_gate_config_and_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Sender A",
        email="p7-mail-a@example.com",
        organization_name="Mail Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Sender B",
        email="p7-mail-b@example.com",
        organization_name="Mail Beta",
    )

    cfg_res = client.get("/api/v1/communications/email-config", headers=headers_a)
    assert cfg_res.status_code == 200
    assert "password" not in cfg_res.text.lower()
    assert cfg_res.json()["email_backend"] == "sandbox"

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={"title": "DevOps Engineer", "status": "published"},
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Meena Synthetic",
            "email": "meena.mail@example.com",
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    # Draft confirmation email; must NOT send before human approval
    draft_res = client.post(
        "/api/v1/communications/draft",
        headers=headers_a,
        json={"application_id": app_id, "comm_type": "application_confirmation"},
    )
    assert draft_res.status_code == 201
    comm_id = draft_res.json()["id"]
    assert draft_res.json()["status"] == "draft"
    assert (
        client.post(f"/api/v1/communications/{comm_id}/send", headers=headers_a).status_code == 409
    )

    # Approve -> Send in sandbox
    client.post(f"/api/v1/communications/{comm_id}/approve", headers=headers_a)
    assert (
        client.post(f"/api/v1/communications/{comm_id}/send", headers=headers_b).status_code == 404
    )
    sent = client.post(f"/api/v1/communications/{comm_id}/send", headers=headers_a)
    assert sent.status_code == 200
    assert sent.json()["status"] == "sent_sandbox"
    assert sent.json()["sent_at"] is not None


def test_workspace_sender_identity_custom_smtp_encryption_and_isolation(
    client: TestClient,
) -> None:
    # 1. Fernet encryption helper round-trip & tamper rejection
    secret = "super-secret-app-password-1234"
    token = encrypt_secret(secret)
    assert token != secret
    assert decrypt_secret(token) == secret
    try:
        decrypt_secret("not-a-valid-fernet-token")
        raise AssertionError("Expected ValueError on tampered token")
    except ValueError:
        pass

    _, headers_a, _ = register_workspace(
        client,
        full_name="Owner A",
        email="ws-mail-a@example.com",
        organization_name="Custom Mail Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Owner B",
        email="ws-mail-b@example.com",
        organization_name="Custom Mail Beta",
    )

    # 2. Save workspace Sender Name, Reply-To & encrypted Custom SMTP
    upd = client.patch(
        "/api/v1/organizations/current",
        headers=headers_a,
        json={
            "email_sender_name": "Alpha Hiring Team",
            "email_reply_to": "replies@alpha-example.com",
            "custom_smtp_enabled": True,
            "custom_smtp_host": "smtp.example.com",
            "custom_smtp_port": 587,
            "custom_smtp_username": "hr@alpha-example.com",
            "custom_smtp_password": secret,
            "custom_smtp_from_email": "careers@alpha-example.com",
            "custom_smtp_use_tls": True,
        },
    )
    assert upd.status_code == 200, upd.text
    assert secret not in upd.text
    assert upd.json()["custom_smtp_password_set"] is True
    assert upd.json()["email_sender_name"] == "Alpha Hiring Team"
    assert upd.json()["email_reply_to"] == "replies@alpha-example.com"
    assert upd.json()["custom_smtp_from_email"] == "careers@alpha-example.com"

    # Audit log must never contain the SMTP password
    audit_logs = client.get("/api/v1/audit/logs", headers=headers_a).text
    assert secret not in audit_logs

    # 3. Subsequent PATCH without password keeps existing password intact
    upd2 = client.patch(
        "/api/v1/organizations/current",
        headers=headers_a,
        json={"email_sender_name": "Alpha Careers"},
    )
    assert upd2.status_code == 200
    assert upd2.json()["custom_smtp_password_set"] is True

    # 4. Org-aware email-config status: Org A = custom_smtp, Org B = sandbox
    cfg_a = client.get("/api/v1/communications/email-config", headers=headers_a).json()
    assert cfg_a["mode"] == "custom_smtp"
    assert cfg_a["smtp_configured"] is True
    assert cfg_a["from_name"] == "Alpha Careers"
    assert cfg_a["from_email"] == "careers@alpha-example.com"
    assert cfg_a["reply_to"] == "replies@alpha-example.com"
    assert secret not in str(cfg_a)

    cfg_b = client.get("/api/v1/communications/email-config", headers=headers_b).json()
    assert cfg_b["mode"] == "sandbox"
    assert cfg_b["smtp_configured"] is False
    assert cfg_b["from_email"] is None

    # 5. Send test email verifies From display name, Reply-To header, and decrypted login
    fake_server = MagicMock()
    with patch("app.services.email_service.smtplib.SMTP") as smtp_cls:
        smtp_cls.return_value.__enter__.return_value = fake_server
        test_res = client.post(
            "/api/v1/organizations/current/email/test",
            headers=headers_a,
            json={"to_email": "verify@example.com"},
        )
    assert test_res.status_code == 200, test_res.text
    assert test_res.json()["ok"] is True
    assert test_res.json()["mode"] == "custom_smtp"
    fake_server.login.assert_called_once_with("hr@alpha-example.com", secret)
    sent_msg = fake_server.send_message.call_args.args[0]
    assert sent_msg["From"] == "Alpha Careers <careers@alpha-example.com>"
    assert sent_msg["Reply-To"] == "replies@alpha-example.com"
    assert sent_msg["To"] == "verify@example.com"

    # 6. Clear password switches Org A cleanly back to sandbox
    cleared = client.patch(
        "/api/v1/organizations/current",
        headers=headers_a,
        json={"clear_custom_smtp_password": True},
    )
    assert cleared.status_code == 200
    assert cleared.json()["custom_smtp_password_set"] is False
    assert (
        client.get("/api/v1/communications/email-config", headers=headers_a).json()["mode"]
        == "sandbox"
    )


def test_custom_smtp_restricted_to_owner_and_admin_only(
    client: TestClient, db_session
) -> None:
    from app.core.security import create_access_token, hash_password
    from app.models.entities import OrganizationMember, User

    _, owner_headers, reg_data = register_workspace(
        client,
        full_name="Company Owner",
        email="smtp-rbac-owner@example.com",
        organization_name="RBAC SMTP Corp",
    )
    org_id = reg_data["organization"]["id"]

    # Owner configures custom SMTP
    owner_upd = client.patch(
        "/api/v1/organizations/current",
        headers=owner_headers,
        json={
            "custom_smtp_enabled": True,
            "custom_smtp_host": "smtp.corp.example.com",
            "custom_smtp_port": 587,
            "custom_smtp_username": "hr@corp.example.com",
            "custom_smtp_password": "owner-only-app-password",
            "custom_smtp_from_email": "careers@corp.example.com",
        },
    )
    assert owner_upd.status_code == 200

    # Create admin, recruiter, and interviewer inside the same workspace
    role_headers: dict[str, dict[str, str]] = {}
    for role in ("admin", "recruiter", "interviewer"):
        member_user = User(
            email=f"smtp-{role}@example.com",
            full_name=f"Member {role.title()}",
            password_hash=hash_password("Pass1234!"),
        )
        db_session.add(member_user)
        db_session.flush()
        db_session.add(
            OrganizationMember(
                organization_id=org_id,
                user_id=member_user.id,
                role=role,
            )
        )
        db_session.commit()
        tok = create_access_token(user_id=member_user.id, org_id=org_id, role=role)
        role_headers[role] = {"Authorization": f"Bearer {tok}"}

    # Admin CAN view SMTP metadata and update SMTP settings
    admin_get = client.get("/api/v1/organizations/current", headers=role_headers["admin"])
    assert admin_get.status_code == 200
    assert admin_get.json()["custom_smtp_host"] == "smtp.corp.example.com"
    assert admin_get.json()["custom_smtp_username"] == "hr@corp.example.com"
    assert admin_get.json()["custom_smtp_password_set"] is True
    assert "owner-only-app-password" not in admin_get.text

    admin_patch = client.patch(
        "/api/v1/organizations/current",
        headers=role_headers["admin"],
        json={"email_sender_name": "Corp Admin Team"},
    )
    assert admin_patch.status_code == 200

    # Recruiter & Interviewer CANNOT view SMTP details, CANNOT update, CANNOT send test email
    for role in ("recruiter", "interviewer"):
        hdrs = role_headers[role]
        read_res = client.get("/api/v1/organizations/current", headers=hdrs)
        assert read_res.status_code == 200
        body = read_res.json()
        assert body["custom_smtp_host"] is None
        assert body["custom_smtp_username"] is None
        assert body["custom_smtp_from_email"] is None
        assert body["custom_smtp_password_set"] is False

        me_res = client.get("/api/v1/auth/me", headers=hdrs)
        assert me_res.status_code == 200
        assert me_res.json()["organization"]["custom_smtp_host"] is None
        assert me_res.json()["organization"]["custom_smtp_username"] is None
        assert me_res.json()["organization"]["custom_smtp_password_set"] is False

        patch_res = client.patch(
            "/api/v1/organizations/current",
            headers=hdrs,
            json={
                "custom_smtp_host": "smtp.attacker.example.com",
                "custom_smtp_password": "sneaky-password",
            },
        )
        assert patch_res.status_code == 403

        test_res = client.post(
            "/api/v1/organizations/current/email/test",
            headers=hdrs,
            json={"to_email": "someone@example.com"},
        )
        assert test_res.status_code == 403

    # Verify stored SMTP host was untouched after unauthorized attempts
    final_owner = client.get("/api/v1/organizations/current", headers=owner_headers).json()
    assert final_owner["custom_smtp_host"] == "smtp.corp.example.com"
    assert final_owner["custom_smtp_username"] == "hr@corp.example.com"

