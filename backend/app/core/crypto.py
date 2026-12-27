from __future__ import annotations

import base64
import hashlib

from app.core.config import Settings, get_settings
from cryptography.fernet import Fernet, InvalidToken


def _get_fernet(settings: Settings | None = None) -> Fernet:
    cfg = settings or get_settings()
    raw_key = cfg.smtp_encryption_key.strip()
    if raw_key:
        return Fernet(raw_key.encode("utf-8"))
    # Deterministic dev/test fallback derived from JWT_SECRET_KEY so keyless local runs work.
    # In production, set a dedicated SMTP_ENCRYPTION_KEY in .env.
    digest = hashlib.sha256(f"{cfg.jwt_secret_key}:smarthire-smtp-v1".encode()).digest()
    derived = base64.urlsafe_b64encode(digest)
    return Fernet(derived)


def encrypt_secret(plaintext: str, *, settings: Settings | None = None) -> str:
    """Encrypt a sensitive string (e.g., workspace SMTP App Password) using Fernet."""
    return _get_fernet(settings).encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_secret(ciphertext: str, *, settings: Settings | None = None) -> str:
    """Decrypt a Fernet-encrypted secret. Raises ValueError if key changed or token corrupted."""
    try:
        return _get_fernet(settings).decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except (InvalidToken, ValueError) as exc:
        raise ValueError("Unable to decrypt stored SMTP credentials.") from exc
