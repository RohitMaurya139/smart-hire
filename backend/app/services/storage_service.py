from __future__ import annotations

import hashlib
import io
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from app.core.config import get_settings
from app.core.exceptions import BadRequestError

ALLOWED_EXTENSIONS: dict[str, set[str]] = {
    ".pdf": {"application/pdf", "application/x-pdf", "application/octet-stream"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/zip",
        "application/octet-stream",
    },
}


@dataclass(frozen=True)
class StoredFile:
    storage_key: str
    safe_original_name: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str


class StorageBackend(Protocol):
    def save(self, *, organization_id: str, extension: str, content: bytes) -> str: ...

    def read(self, storage_key: str) -> bytes: ...

    def delete(self, storage_key: str) -> None: ...


class LocalFilesystemStorage:
    """Safe local disk storage behind `StorageBackend` protocol.

    Never uses user-supplied filenames for storage paths; enforces `Path.resolve()`
    containment to prevent path traversal attacks.
    """

    def __init__(self, base_dir: str | Path) -> None:
        self.base_dir = Path(base_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, storage_key: str) -> Path:
        if ".." in storage_key or storage_key.startswith(("/", "\\")):
            raise BadRequestError("Invalid storage key.", code="INVALID_STORAGE_KEY")
        target = (self.base_dir / storage_key).resolve()
        try:
            target.relative_to(self.base_dir)
        except ValueError as exc:
            raise BadRequestError("Storage path traversal blocked.", code="PATH_TRAVERSAL") from exc
        return target

    def save(self, *, organization_id: str, extension: str, content: bytes) -> str:
        safe_org = "".join(ch for ch in organization_id if ch.isalnum() or ch == "-")
        if not safe_org:
            raise BadRequestError("Invalid organization scope for storage.")
        key = f"{safe_org}/{uuid.uuid4().hex}{extension}"
        path = self._resolve_safe_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return key

    def read(self, storage_key: str) -> bytes:
        path = self._resolve_safe_path(storage_key)
        return path.read_bytes()

    def delete(self, storage_key: str) -> None:
        path = self._resolve_safe_path(storage_key)
        if path.exists():
            path.unlink()


def get_storage_backend() -> LocalFilesystemStorage:
    settings = get_settings()
    return LocalFilesystemStorage(settings.local_storage_path)


def sanitize_filename(filename: str) -> str:
    # Strip any directory components (Windows or POSIX) and truncate cleanly
    basename = filename.replace("\\", "/").split("/")[-1].strip()
    cleaned = "".join(ch for ch in basename if ch.isalnum() or ch in "._- ")
    return (cleaned or "resume")[:200]


def validate_resume_upload(
    *,
    filename: str,
    content_type: str | None,
    content: bytes,
    max_size_mb: int | None = None,
) -> tuple[str, str, str]:
    """Validate extension, size, MIME type, and file magic bytes/archive structure.

    Returns `(extension, canonical_mime_type, sha256_hex)`.
    """
    settings = get_settings()
    max_bytes = (max_size_mb or settings.max_upload_size_mb) * 1024 * 1024

    if not content:
        raise BadRequestError("Uploaded file is empty.", code="EMPTY_FILE")
    if len(content) > max_bytes:
        limit_mb = max_size_mb or settings.max_upload_size_mb
        raise BadRequestError(
            f"File exceeds maximum allowed size of {limit_mb} MB.",
            code="FILE_TOO_LARGE",
        )

    ext = Path(filename.strip()).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise BadRequestError(
            "Only PDF (.pdf) and Word (.docx) resumes are supported.",
            code="UNSUPPORTED_FILE_TYPE",
        )

    mime = (content_type or "application/octet-stream").split(";")[0].strip().lower()
    if mime not in ALLOWED_EXTENSIONS[ext]:
        raise BadRequestError(
            f"MIME type '{mime}' does not match '{ext}' resume format.",
            code="MIME_MISMATCH",
        )

    if ext == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise BadRequestError(
                "File content does not match a valid PDF header.",
                code="INVALID_PDF_SIGNATURE",
            )
        canonical_mime = "application/pdf"
    else:
        if not content.startswith(b"PK\x03\x04"):
            raise BadRequestError(
                "File content does not match a valid DOCX archive.",
                code="INVALID_DOCX_SIGNATURE",
            )
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                names = set(zf.namelist())
                if "word/document.xml" not in names:
                    raise BadRequestError(
                        "DOCX archive is missing required document content.",
                        code="INVALID_DOCX_STRUCTURE",
                    )
        except zipfile.BadZipFile as exc:
            raise BadRequestError(
                "Uploaded DOCX file is corrupted or unreadable.",
                code="CORRUPT_DOCX",
            ) from exc
        canonical_mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    digest = hashlib.sha256(content).hexdigest()
    return ext, canonical_mime, digest
