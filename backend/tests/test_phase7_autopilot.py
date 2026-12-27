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


def test_public_apply_autopilot_matches_and_queues_confirmation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Autopilot HR",
        email="p7-ap-a@example.com",
        organization_name="Autopilot Org A",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Python API Engineer",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "Python", "importance": "required", "weight": 8},
                {"category": "skill", "label": "FastAPI", "importance": "required", "weight": 6},
            ],
        },
    ).json()

    pdf_bytes = _make_minimal_pdf()
    apply_res = client.post(
        f"/api/v1/public/jobs/{job['id']}/apply",
        data={
            "full_name": "Priya Synthetic",
            "email": "priya.p7@example.com",
            "location": "Bengaluru",
            "consent_given": "true",
        },
        files={"resume": ("priya.pdf", pdf_bytes, "application/pdf")},
    )
    assert apply_res.status_code == 201, apply_res.text
    apply_data = apply_res.json()
    app_id = apply_data["application_id"]
    # Internal match coverage % must NEVER leak to anonymous public applicant
    assert all("coverage" not in a.lower() for a in apply_data["autopilot_actions"])
    assert any("confirmation" in a.lower() for a in apply_data["autopilot_actions"])

    # Internally, Autopilot ran matching AND queued confirmation draft automatically
    matches = client.get(f"/api/v1/matching/applications/{app_id}", headers=headers_a)
    assert matches.status_code == 200
    assert len(matches.json()) == 1

    comms = client.get(f"/api/v1/communications?application_id={app_id}", headers=headers_a).json()
    assert len(comms) == 1
    assert comms[0]["comm_type"] == "application_confirmation"
    assert comms[0]["status"] == "draft"


def test_stage_transitions_trigger_idempotent_autopilot_and_respect_toggle(
    client: TestClient,
) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Lead Recruiter",
        email="p7-stage-a@example.com",
        organization_name="Stage Autopilot Org",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Backend Lead",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "PostgreSQL", "importance": "required", "weight": 8},
            ],
        },
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Vikram Synthetic",
            "email": "vikram.p7@example.com",
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    # 0. Candidate creation with job_id triggered Autopilot (auto-match + confirmation draft)
    init_matches = client.get(f"/api/v1/matching/applications/{app_id}", headers=headers_a)
    assert init_matches.status_code == 200
    assert len(init_matches.json()) == 1
    init_comms = client.get(
        f"/api/v1/communications?application_id={app_id}", headers=headers_a
    ).json()
    assert len(init_comms) == 1
    assert init_comms[0]["comm_type"] == "application_confirmation"
    assert init_comms[0]["status"] == "draft"

    # 1. Move to interview -> creates round + unapproved questions + invite draft
    iv_stage = client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "interview", "decision_reason": "Strong profile"},
    )
    assert iv_stage.status_code == 200
    actions = iv_stage.json()["autopilot_actions"]
    assert len(actions) == 3

    interviews = client.get("/api/v1/interviews", headers=headers_a).json()
    assert len(interviews) == 1
    assert len(interviews[0]["questions"]) == 4
    assert all(q["is_approved"] is False for q in interviews[0]["questions"])

    comms = client.get(f"/api/v1/communications?application_id={app_id}", headers=headers_a).json()
    assert any(c["comm_type"] == "interview_invitation" and c["status"] == "draft" for c in comms)

    # Re-entering interview stage is idempotent (no duplicate round or invite)
    client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "screening"},
    )
    client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "interview"},
    )
    assert len(client.get("/api/v1/interviews", headers=headers_a).json()) == 1

    # 2. Move to shortlisted -> queues status_update draft (never auto-sent)
    client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "shortlisted"},
    )
    after_sl = client.get(
        f"/api/v1/communications?application_id={app_id}", headers=headers_a
    ).json()
    assert len(after_sl) >= 2
    assert any(c["comm_type"] == "status_update" and c["status"] == "draft" for c in after_sl)

    # 3. Move to selected -> initializes onboarding record + offer draft
    sel = client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "selected", "decision_reason": "Team consensus"},
    )
    assert sel.status_code == 200
    assert any("onboarding" in a.lower() for a in sel.json()["autopilot_actions"])
    onb = client.get("/api/v1/onboarding-records", headers=headers_a).json()
    assert len(onb) == 1
    assert onb[0]["status"] == "pending"

    # 4. Disabling autopilot_enabled stops automatic actions on new candidates
    upd_org = client.patch(
        "/api/v1/organizations/current",
        headers=headers_a,
        json={"autopilot_enabled": False},
    )
    assert upd_org.status_code == 200
    assert upd_org.json()["autopilot_enabled"] is False

    cand2 = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Manual Only",
            "email": "manual.p7@example.com",
            "job_id": job["id"],
        },
    ).json()
    app2_id = cand2["applications"][0]["id"]
    manual_res = client.patch(
        f"/api/v1/applications/{app2_id}/stage",
        headers=headers_a,
        json={"stage": "interview"},
    )
    assert manual_res.status_code == 200
    assert manual_res.json()["autopilot_actions"] == []
    assert len(client.get("/api/v1/interviews", headers=headers_a).json()) == 1
    assert (
        client.get(f"/api/v1/matching/applications/{app2_id}", headers=headers_a).json() == []
    )
    assert (
        client.get(f"/api/v1/communications?application_id={app2_id}", headers=headers_a).json()
        == []
    )
