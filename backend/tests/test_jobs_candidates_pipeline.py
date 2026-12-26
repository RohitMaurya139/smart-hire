from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_full_job_candidate_application_pipeline_and_analytics(client: TestClient) -> None:
    _, headers, _ = register_workspace(
        client,
        full_name="Recruiter Owner",
        email="recruiter@kaveri.example.com",
        organization_name="Kaveri Tech",
    )

    # Create job with structured requirements
    job_res = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Python Backend Developer",
            "department": "Engineering",
            "location": "Bengaluru",
            "work_mode": "hybrid",
            "experience_min_years": 2,
            "experience_max_years": 5,
            "salary_min": 1000000,
            "salary_max": 1800000,
            "status": "draft",
            "requirements": [
                {"category": "skill", "label": "FastAPI", "importance": "required", "weight": 9},
                {
                    "category": "skill",
                    "label": "PostgreSQL",
                    "importance": "preferred",
                    "weight": 5,
                },
            ],
        },
    )
    assert job_res.status_code == 201
    job = job_res.json()
    assert len(job["requirements"]) == 2

    # Invalid salary range rejected
    bad_range = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={"title": "Bad Range", "salary_min": 200, "salary_max": 100},
    )
    assert bad_range.status_code == 400

    # Publish job -> appears on public endpoint
    pub = client.post(
        f"/api/v1/jobs/{job['id']}/status", headers=headers, json={"status": "published"}
    )
    assert pub.status_code == 200
    assert pub.json()["status"] == "published"
    assert client.get("/api/v1/public/jobs").json()["total"] == 1

    # Create candidate and link application
    cand_res = client.post(
        "/api/v1/candidates",
        headers=headers,
        json={
            "full_name": "Kiran Mehta",
            "email": "kiran@example.com",
            "current_title": "Backend Engineer",
            "skills": ["Python", "FastAPI", "fastapi"],
            "consent_given": True,
        },
    )
    assert cand_res.status_code == 201
    cand = cand_res.json()
    assert cand["skills"] == ["Python", "FastAPI"]  # deduplicated case-insensitively

    app_res = client.post(
        "/api/v1/applications",
        headers=headers,
        json={"job_id": job["id"], "candidate_id": cand["id"]},
    )
    assert app_res.status_code == 201
    app_id = app_res.json()["id"]

    # Duplicate application prevented
    dup_app = client.post(
        "/api/v1/applications",
        headers=headers,
        json={"job_id": job["id"], "candidate_id": cand["id"]},
    )
    assert dup_app.status_code == 409

    # Human stage transition
    stage_res = client.patch(
        f"/api/v1/applications/{app_id}/stage",
        headers=headers,
        json={"stage": "shortlisted", "decision_reason": "Strong FastAPI experience."},
    )
    assert stage_res.status_code == 200
    assert stage_res.json()["stage"] == "shortlisted"

    # Analytics reflects exact state
    analytics = client.get("/api/v1/analytics/overview", headers=headers).json()
    assert analytics["total_jobs"] == 1
    assert analytics["active_jobs"] == 1
    assert analytics["total_candidates"] == 1
    assert analytics["total_applications"] == 1
    stage_map = {item["stage"]: item["count"] for item in analytics["stage_breakdown"]}
    assert stage_map["shortlisted"] == 1

    # Audit log recorded human actions
    logs = client.get("/api/v1/audit/logs", headers=headers).json()
    actions = {item["action"] for item in logs["items"]}
    assert "job_created" in actions
    assert "job_status_changed" in actions
    assert "application_stage_changed" in actions


def test_last_owner_role_protection_and_invite(client: TestClient) -> None:
    _, headers, _ = register_workspace(
        client,
        full_name="Solo Owner",
        email="solo@acme.example.com",
        organization_name="Acme Hiring",
    )
    members = client.get("/api/v1/members", headers=headers).json()
    assert len(members) == 1
    owner_member_id = members[0]["id"]

    demote = client.patch(
        f"/api/v1/members/{owner_member_id}/role",
        headers=headers,
        json={"role": "recruiter"},
    )
    assert demote.status_code == 400

    invite = client.post(
        "/api/v1/members/invitations",
        headers=headers,
        json={"email": "new.recruiter@acme.example.com", "role": "recruiter"},
    )
    assert invite.status_code == 201
    assert invite.json()["dev_invite_token"]
    assert len(client.get("/api/v1/members/invitations", headers=headers).json()) == 1
