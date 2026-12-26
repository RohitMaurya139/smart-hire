from __future__ import annotations

import io
from dataclasses import dataclass

from app.core.exceptions import BadRequestError
from docx import Document
from pypdf import PdfReader
from pypdf.errors import PdfReadError


@dataclass(frozen=True)
class ExtractionResult:
    text: str
    page_count: int
    format: str
    warnings: list[str]


def extract_resume_text(*, content: bytes, extension: str) -> ExtractionResult:
    """Extract clean text locally from PDF or DOCX bytes (zero external calls)."""
    ext = extension.strip().lower()
    if ext == ".pdf":
        return _extract_pdf(content)
    if ext == ".docx":
        return _extract_docx(content)
    raise BadRequestError(
        f"Unsupported format for text extraction: '{ext}'.",
        code="UNSUPPORTED_FILE_TYPE",
    )


def _extract_pdf(content: bytes) -> ExtractionResult:
    try:
        reader = PdfReader(io.BytesIO(content))
    except PdfReadError as exc:
        raise BadRequestError(
            "Unable to read PDF file. It may be corrupted or malformed.",
            code="CORRUPT_PDF",
        ) from exc

    if reader.is_encrypted:
        raise BadRequestError(
            "Password-protected or encrypted PDFs are not supported. "
            "Please upload an unlocked PDF.",
            code="ENCRYPTED_PDF",
        )

    chunks: list[str] = []
    warnings: list[str] = []
    for idx, page in enumerate(reader.pages, start=1):
        try:
            page_text = (page.extract_text() or "").strip()
        except Exception:
            page_text = ""
            warnings.append(f"Could not extract text from page {idx}.")
        if page_text:
            chunks.append(f"[Page {idx}]\n{page_text}")

    full_text = "\n\n".join(chunks).strip()
    if not full_text:
        warnings.append(
            "No embedded text found (possibly a scanned image PDF). Manual entry recommended."
        )
    return ExtractionResult(
        text=full_text,
        page_count=len(reader.pages),
        format="pdf",
        warnings=warnings,
    )


def _extract_docx(content: bytes) -> ExtractionResult:
    try:
        doc = Document(io.BytesIO(content))
    except Exception as exc:
        raise BadRequestError(
            "Unable to parse DOCX file content.",
            code="CORRUPT_DOCX",
        ) from exc

    lines: list[str] = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            lines.append(text)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                lines.append(row_text)

    full_text = "\n".join(lines).strip()
    warnings: list[str] = []
    if not full_text:
        warnings.append("DOCX document contained no readable text.")
    return ExtractionResult(
        text=full_text,
        page_count=1,
        format="docx",
        warnings=warnings,
    )
