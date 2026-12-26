from __future__ import annotations

import smtplib
from unittest.mock import MagicMock, patch

from app.core.config import Settings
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
