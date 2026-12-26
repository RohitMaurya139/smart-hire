from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import formataddr

from app.core.config import Settings, get_settings


@dataclass(frozen=True)
class EmailDeliveryResult:
    ok: bool
    status: str  # "sent" | "sent_sandbox" | "failed"
    error_summary: str | None = None


def send_candidate_email(
    *,
    to_email: str,
    subject: str,
    body_text: str,
    settings: Settings | None = None,
) -> EmailDeliveryResult:
    """Send an approved email via stdlib SMTP (or local sandbox by default).

    Security guarantees:
    - Never logs SMTP passwords or full email bodies.
    - Never dispatches external email when `EMAIL_BACKEND != 'smtp'`.
    """
    cfg = settings or get_settings()
    backend = (cfg.email_backend or "sandbox").strip().lower()
    if backend != "smtp":
        return EmailDeliveryResult(ok=True, status="sent_sandbox")

    if not cfg.smtp_configured:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            error_summary=(
                "SMTP is selected but credentials are incomplete. "
                "Set SMTP_HOST, SMTP_USERNAME, SMTP_PASSWORD, and SMTP_FROM_EMAIL in .env."
            ),
        )

    from_addr = cfg.smtp_from_email.strip() or cfg.smtp_username.strip()
    msg = EmailMessage()
    msg["From"] = formataddr((cfg.smtp_from_name.strip() or "SmartHire", from_addr))
    msg["To"] = to_email.strip()
    msg["Subject"] = subject.strip()
    msg.set_content(body_text)

    try:
        with smtplib.SMTP(cfg.smtp_host.strip(), int(cfg.smtp_port), timeout=15) as server:
            server.ehlo()
            if cfg.smtp_use_tls:
                server.starttls()
                server.ehlo()
            server.login(cfg.smtp_username.strip(), cfg.smtp_password)
            server.send_message(msg)
        return EmailDeliveryResult(ok=True, status="sent")
    except smtplib.SMTPAuthenticationError:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            error_summary="SMTP authentication failed. Verify SMTP_USERNAME and App Password.",
        )
    except (smtplib.SMTPException, OSError) as exc:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            error_summary=f"SMTP delivery failed ({type(exc).__name__}).",
        )
