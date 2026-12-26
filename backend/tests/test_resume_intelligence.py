from __future__ import annotations

import io
import zipfile

from docx import Document
from fastapi.testclient import TestClient
from tests.conftest import register_workspace

from ai_engine.workflows.matcher import (
    RequirementEvidenceOutput,
    RequirementSpec,
    compute_deterministic_coverage,
)


def _make_docx_bytes(lines: list[str]) -> bytes:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_upload_validation_rejects_bad_types_and_fake_signatures(client: TestClient) -> None:
    _, headers, _ = register_workspace(
        client,
        full_name="Recruiter Sec",
        email="sec-resume@example.com",
        organization_name="Security Org",
    )

    # Disallowed extension
    r_exe = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("malware.exe", b"MZ1234", "application/octet-stream")},
    )
    assert r_exe.status_code == 400

    # Spoofed PDF extension without %PDF- header
    r_fake_pdf = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
    )
    assert r_fake_pdf.status_code == 400

    # Fake ZIP missing word/document.xml
    bad_zip = io.BytesIO()
    with zipfile.ZipFile(bad_zip, "w") as zf:
        zf.writestr("hello.txt", "nope")
    r_bad_docx = client.post(
        "/api/v1/resumes/upload",
        headers=headers,
        files={
            "file": (
                "evil.docx",
                bad_zip.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert r_bad_docx.status_code == 400


def test_docx_upload_parse_explainable_match_and_tenant_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Org A Owner",
        email="resume-a@example.com",
        organization_name="Resume Org A",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Org B Owner",
        email="resume-b@example.com",
        organization_name="Resume Org B",
    )

    # Create published job with structured requirements
    job_res = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Senior Python Engineer",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "FastAPI", "importance": "required", "weight": 8},
                {
                    "category": "skill",
                    "label": "Kubernetes",
                    "importance": "preferred",
                    "weight": 2,
                },
            ],
        },
    )
    assert job_res.status_code == 201
    job_id = job_res.json()["id"]

    # Public apply WITHOUT consent must fail
    docx_bytes = _make_docx_bytes(
        [
            "Rohan Kulkarni",
            "rohan.synth@example.com",
            "4 years experience building REST APIs with Python, FastAPI, and PostgreSQL.",
            "B.Tech Computer Science, Pune University 2020",
        ]
    )
    no_consent = client.post(
        f"/api/v1/public/jobs/{job_id}/apply",
        data={
            "full_name": "Rohan Kulkarni",
            "email": "rohan.synth@example.com",
            "consent_given": "false",
        },
        files={
            "resume": (
                "../traversal/rohan_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert no_consent.status_code == 400

    # Public apply WITH consent succeeds and sanitizes traversal filename
    applied = client.post(
        f"/api/v1/public/jobs/{job_id}/apply",
        data={
            "full_name": "Rohan Kulkarni",
            "email": "rohan.synth@example.com",
            "consent_given": "true",
        },
        files={
            "resume": (
                "../traversal/rohan_resume.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert applied.status_code == 201, applied.text
    resume_id = applied.json()["resume_id"]
    app_id = applied.json()["application_id"]

    detail = client.get(f"/api/v1/resumes/{resume_id}", headers=headers_a)
    assert detail.status_code == 200
    body = detail.json()
    assert "traversal" not in body["resume"]["original_filename"]
    assert "FastAPI" in [s["skill_name"] for s in body["skills"]]
    assert "FastAPI" in (body["resume"]["extracted_text"] or "")

    # Explainable matching: FastAPI -> evidence_found, Kubernetes -> not_found (80.0%)
    match_res = client.post(f"/api/v1/matching/applications/{app_id}/run", headers=headers_a)
    assert match_res.status_code == 201
    match = match_res.json()
    assert match["coverage_percent"] == 80.0
    ev_map = {e["requirement_label"]: e["evidence_status"] for e in match["evidence_items"]}
    assert ev_map["FastAPI"] == "evidence_found"
    assert ev_map["Kubernetes"] == "not_found"

    # Cross-tenant isolation: Org B MUST NOT see Org A's resumes or matching runs
    assert client.get(f"/api/v1/resumes/{resume_id}", headers=headers_b).status_code == 404
    assert client.get("/api/v1/resumes", headers=headers_b).json() == []
    resp_b = client.get(f"/api/v1/matching/applications/{app_id}", headers=headers_b)
    assert resp_b.status_code == 404


def test_deterministic_coverage_formula() -> None:
    reqs = [
        RequirementSpec("1", "Python", None, "required", 6),
        RequirementSpec("2", "SQL", None, "required", 4),
    ]
    items = [
        RequirementEvidenceOutput(requirement_label="Python", evidence_status="evidence_found"),
        RequirementEvidenceOutput(requirement_label="SQL", evidence_status="needs_verification"),
    ]
    # (6 * 1.0 + 4 * 0.5) / 10 = 80.0%
    assert compute_deterministic_coverage(reqs, items) == 80.0
