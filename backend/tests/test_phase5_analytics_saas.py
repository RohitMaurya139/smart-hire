from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_detailed_analytics_and_ai_usage_metering(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Analytics A",
        email="p5-an-a@example.com",
        organization_name="Analytics Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Analytics B",
        email="p5-an-b@example.com",
        organization_name="Analytics Beta",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={"title": "Data Engineer", "status": "published"},
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Kavya Synthetic",
            "email": "kavya.p5@example.com",
            "location": "Pune",
            "total_experience_years": 4.5,
            "skills": ["Python", "SQL", "Airflow"],
            "job_id": job["id"],
            "consent_given": True,
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    # Move to selected so avg_time_to_hire_days is computed
    stage_res = client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "selected", "decision_reason": "Strong interview debrief"},
    )
    assert stage_res.status_code == 200

    # Trigger one AI run (assistant chat in mock mode)
    client.post(
        "/api/v1/assistant/chat",
        headers=headers_a,
        json={"message": "Summarize pipeline"},
    )

    det_a = client.get("/api/v1/analytics/detailed?days=14", headers=headers_a)
    assert det_a.status_code == 200
    body = det_a.json()
    assert body["total_applications"] == 1
    assert body["selected_count"] == 1
    assert body["avg_time_to_hire_days"] is not None
    assert len(body["applications_by_date"]) == 14
    assert body["applications_by_job"][0]["title"] == "Data Engineer"
    assert body["ai_usage"]["total_runs"] >= 1
    assert body["ai_usage"]["completed_runs"] >= 1

    # Org B sees strictly zero records
    det_b = client.get("/api/v1/analytics/detailed?days=14", headers=headers_b).json()
    assert det_b["total_applications"] == 0
    assert det_b["avg_time_to_hire_days"] is None
    assert det_b["ai_usage"]["total_runs"] == 0


def test_member_lifecycle_invitation_revoke_and_csv_export(client: TestClient) -> None:
    _, headers_owner, _ = register_workspace(
        client,
        full_name="Owner P5",
        email="p5-owner@example.com",
        organization_name="SaaS Admin Org",
    )

    # Self-deactivation blocked
    members = client.get("/api/v1/members", headers=headers_owner).json()
    owner_member_id = members[0]["id"]
    self_deact = client.delete(f"/api/v1/members/{owner_member_id}", headers=headers_owner)
    assert self_deact.status_code == 400

    # Create and revoke invitation
    inv = client.post(
        "/api/v1/members/invitations",
        headers=headers_owner,
        json={"email": "temp-invite@example.com", "role": "recruiter"},
    )
    assert inv.status_code == 201
    inv_id = inv.json()["id"]
    rev = client.post(
        f"/api/v1/members/invitations/{inv_id}/revoke",
        headers=headers_owner,
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "revoked"

    # Candidate advanced filters + privacy-safe CSV export (formula injection neutralized)
    client.post(
        "/api/v1/candidates",
        headers=headers_owner,
        json={
            "full_name": "=HYPERLINK(\"http://bad.example\",\"Click\")",
            "email": "secret-email@example.com",
            "phone": "+91-90000-00000",
            "location": "Bengaluru",
            "total_experience_years": 6.0,
            "skills": ["Python", "FastAPI"],
            "consent_given": True,
        },
    )
    client.post(
        "/api/v1/candidates",
        headers=headers_owner,
        json={
            "full_name": "Junior Candidate",
            "email": "junior@example.com",
            "location": "Mumbai",
            "total_experience_years": 1.0,
            "skills": ["HTML"],
            "consent_given": False,
        },
    )

    filtered = client.get(
        "/api/v1/candidates?location=Bengaluru&min_experience=3&skill=python&consent_only=true",
        headers=headers_owner,
    )
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["location"] == "Bengaluru"

    csv_res = client.get("/api/v1/candidates/export", headers=headers_owner)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    csv_text = csv_res.text
    # Privacy-safe: omits email and phone
    assert "secret-email@example.com" not in csv_text
    assert "+91-90000-00000" not in csv_text
    # Formula injection neutralized with leading apostrophe
    assert "'=HYPERLINK" in csv_text

    logs = client.get("/api/v1/audit/logs?entity_type=candidate", headers=headers_owner).json()
    assert any(item["action"] == "candidates_exported" for item in logs["items"])


def test_onboarding_records_lifecycle_and_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="HR A",
        email="p5-onb-a@example.com",
        organization_name="Onboard Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="HR B",
        email="p5-onb-b@example.com",
        organization_name="Onboard Beta",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={"title": "Frontend Lead", "status": "published"},
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Riya Synthetic",
            "email": "riya.p5@example.com",
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    # Rejects onboarding before 'selected' stage
    too_early = client.post(
        "/api/v1/onboarding-records",
        headers=headers_a,
        json={"application_id": app_id, "joining_date": "2027-01-15"},
    )
    assert too_early.status_code == 409

    # Test manual onboarding creation path with Autopilot disabled
    client.patch(
        "/api/v1/organizations/current",
        headers=headers_a,
        json={"autopilot_enabled": False},
    )

    # Move to selected, then create onboarding record manually
    client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers_a,
        json={"stage": "selected", "decision_reason": "Final offer approved by team"},
    )
    created = client.post(
        "/api/v1/onboarding-records",
        headers=headers_a,
        json={"application_id": app_id, "joining_date": "2027-01-15"},
    )
    assert created.status_code == 201
    rec = created.json()
    rec_id = rec["id"]
    assert rec["status"] == "pending"
    assert len(rec["checklist"]) == 5

    # Duplicate prevented
    dup = client.post(
        "/api/v1/onboarding-records",
        headers=headers_a,
        json={"application_id": app_id},
    )
    assert dup.status_code == 409

    # Update checklist + status
    checklist = rec["checklist"]
    checklist[0]["completed"] = True
    upd = client.patch(
        f"/api/v1/onboarding-records/{rec_id}",
        headers=headers_a,
        json={"status": "in_progress", "checklist": checklist},
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "in_progress"
    assert upd.json()["checklist"][0]["completed"] is True

    # Cross-tenant isolation
    assert client.get("/api/v1/onboarding-records", headers=headers_b).json() == []
    assert (
        client.patch(
            f"/api/v1/onboarding-records/{rec_id}",
            headers=headers_b,
            json={"status": "completed"},
        ).status_code
        == 404
    )
