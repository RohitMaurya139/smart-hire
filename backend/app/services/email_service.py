from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from email.utils import formataddr
from typing import TYPE_CHECKING

from app.core.config import Settings, get_settings
from app.core.crypto import decrypt_secret

if TYPE_CHECKING:
    from app.models.entities import Organization


@dataclass(frozen=True)
class EmailDeliveryResult:
    ok: bool
    status: str  # "sent" | "sent_sandbox" | "failed"
    error_summary: str | None = None
    mode: str = "sandbox"  # "custom_smtp" | "platform_smtp" | "sandbox"


@dataclass(frozen=True)
class ResolvedEmailConfig:
    mode: str  # "custom_smtp" | "platform_smtp" | "sandbox"
    host: str
    port: int
    username: str
    password: str
    from_email: str | None
    from_name: str
    reply_to: str | None
    use_tls: bool
    decrypt_error: str | None = None

    @property
    def smtp_configured(self) -> bool:
        return self.mode in ("custom_smtp", "platform_smtp")


def resolve_org_email_config(
    org: Organization | None = None,
    *,
    settings: Settings | None = None,
) -> ResolvedEmailConfig:
    """Resolve effective outbound email identity with priority:
    1. Workspace custom SMTP (encrypted in DB) when enabled & complete.
    2. Platform fallback SMTP (.env) with workspace sender name + Reply-To.
    3. Local sandbox mode (default, zero external emails dispatched).
    """
    cfg = settings or get_settings()
    from_name = (
        (org.email_sender_name or "").strip()
        if org is not None
        else ""
    ) or (
        org.name.strip() if (org is not None and org.name) else ""
    ) or cfg.smtp_from_name.strip() or "SmartHire"
    reply_to = ((org.email_reply_to or "").strip() or None) if org is not None else None

    # 1. Per-workspace custom SMTP
    if org is not None and org.custom_smtp_enabled:
        host = (org.custom_smtp_host or "").strip()
        username = (org.custom_smtp_username or "").strip()
        from_email = (org.custom_smtp_from_email or "").strip() or username
        enc_password = org.custom_smtp_password_encrypted or ""
        if host and username and from_email and enc_password:
            try:
                password = decrypt_secret(enc_password, settings=cfg)
                return ResolvedEmailConfig(
                    mode="custom_smtp",
                    host=host,
                    port=int(org.custom_smtp_port or 587),
                    username=username,
                    password=password,
                    from_email=from_email,
                    from_name=from_name,
                    reply_to=reply_to,
                    use_tls=bool(org.custom_smtp_use_tls),
                )
            except ValueError as exc:
                return ResolvedEmailConfig(
                    mode="sandbox",
                    host="",
                    port=587,
                    username="",
                    password="",
                    from_email=from_email,
                    from_name=from_name,
                    reply_to=reply_to,
                    use_tls=True,
                    decrypt_error=str(exc),
                )

    # 2. Platform fallback SMTP (.env)
    backend = (cfg.email_backend or "sandbox").strip().lower()
    if backend == "smtp" and cfg.smtp_configured:
        from_addr = cfg.smtp_from_email.strip() or cfg.smtp_username.strip()
        return ResolvedEmailConfig(
            mode="platform_smtp",
            host=cfg.smtp_host.strip(),
            port=int(cfg.smtp_port),
            username=cfg.smtp_username.strip(),
            password=cfg.smtp_password,
            from_email=from_addr,
            from_name=from_name,
            reply_to=reply_to,
            use_tls=bool(cfg.smtp_use_tls),
        )

    # 3. Safe sandbox mode
    return ResolvedEmailConfig(
        mode="sandbox",
        host="",
        port=587,
        username="",
        password="",
        from_email=None,
        from_name=from_name,
        reply_to=reply_to,
        use_tls=True,
    )


def send_candidate_email(
    *,
    to_email: str,
    subject: str,
    body_text: str,
    organization: Organization | None = None,
    settings: Settings | None = None,
) -> EmailDeliveryResult:
    """Send an approved email via workspace custom SMTP, platform SMTP, or sandbox.

    Security guarantees:
    - Never logs SMTP passwords, encrypted blobs, or full email bodies.
    - Sets Reply-To so candidate replies reach the organization's HR inbox.
    - Never dispatches external email in sandbox mode.
    """
    cfg = settings or get_settings()
    resolved = resolve_org_email_config(organization, settings=cfg)

    if resolved.decrypt_error:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            mode="custom_smtp",
            error_summary=resolved.decrypt_error,
        )

    if resolved.mode == "sandbox":
        backend = (cfg.email_backend or "sandbox").strip().lower()
        if backend == "smtp" and not cfg.smtp_configured:
            return EmailDeliveryResult(
                ok=False,
                status="failed",
                mode="sandbox",
                error_summary=(
                    "SMTP is selected but credentials are incomplete. "
                    "Configure workspace Custom SMTP in Settings or platform SMTP in .env."
                ),
            )
        return EmailDeliveryResult(ok=True, status="sent_sandbox", mode="sandbox")

    from_addr = resolved.from_email or resolved.username
    msg = EmailMessage()
    msg["From"] = formataddr((resolved.from_name, from_addr))
    msg["To"] = to_email.strip()
    if resolved.reply_to:
        msg["Reply-To"] = resolved.reply_to
    msg["Subject"] = subject.strip()
    msg.set_content(body_text)

    try:
        if resolved.port == 465:
            with smtplib.SMTP_SSL(resolved.host, resolved.port, timeout=15) as server:
                server.ehlo()
                server.login(resolved.username, resolved.password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(resolved.host, resolved.port, timeout=15) as server:
                server.ehlo()
                if resolved.use_tls:
                    server.starttls()
                    server.ehlo()
                server.login(resolved.username, resolved.password)
                server.send_message(msg)
        return EmailDeliveryResult(ok=True, status="sent", mode=resolved.mode)
    except smtplib.SMTPAuthenticationError:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            mode=resolved.mode,
            error_summary=(
                "SMTP authentication failed. Verify SMTP username and App Password."
            ),
        )
    except (smtplib.SMTPException, OSError) as exc:
        return EmailDeliveryResult(
            ok=False,
            status="failed",
            mode=resolved.mode,
            error_summary=f"SMTP delivery failed ({type(exc).__name__}).",
        )
