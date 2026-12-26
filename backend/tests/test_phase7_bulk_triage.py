from __future__ import annotations

import io

from fastapi.testclient import TestClient
from pypdf import PdfWriter
from tests.conftest import register_workspace


def _make_minimal_pdf() -> bytes:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def test_bulk_upload_partial_failure_evidence_sort_and_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Recruiter Bulk",
        email="p7-bulk-a@example.com",
        organization_name="Bulk Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Other Org",
        email="p7-bulk-b@example.com",
        organization_name="Bulk Beta",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Full-Stack Engineer",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "Python", "importance": "required", "weight": 8},
                {"category": "skill", "label": "React", "importance": "preferred", "weight": 4},
            ],
        },
    ).json()

    pdf_bytes = _make_minimal_pdf()
    res = client.post(
        "/api/v1/resumes/bulk-upload",
        headers=headers_a,
        data={"job_id": job["id"]},
        files=[
            ("files", ("cand_one.pdf", pdf_bytes, "application/pdf")),
            ("files", ("bad_payload.exe", b"MZ\x90\x00not-a-resume", "application/octet-stream")),
            ("files", ("cand_two.pdf", pdf_bytes, "application/pdf")),
        ],
    )
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["total_files"] == 3
    assert body["failed"] == 1
    assert body["succeeded"] + body["needs_review"] == 2
    assert len(body["items"]) == 3

    # Failed item sorted to bottom; valid items carry application_id + coverage_percent
    assert body["items"][-1]["status"] == "failed"
    assert body["items"][-1]["filename"] == "bad_payload.exe"
    for valid_item in body["items"][:2]:
        assert valid_item["application_id"] is not None
        assert valid_item["coverage_percent"] is not None

    # Audit log records batch event
    logs = client.get("/api/v1/audit/logs?entity_type=resume_file", headers=headers_a).json()
    assert any(item["action"] == "resumes_bulk_uploaded" for item in logs["items"])

    # Cross-tenant isolation: Org B cannot bulk-upload into Org A's job
    blocked = client.post(
        "/api/v1/resumes/bulk-upload",
        headers=headers_b,
        data={"job_id": job["id"]},
        files=[("files", ("sneaky.pdf", pdf_bytes, "application/pdf"))],
    )
    assert blocked.status_code == 404
