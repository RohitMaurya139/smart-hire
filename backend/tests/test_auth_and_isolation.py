from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_health_endpoint_reports_mock_ai(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["ai_provider"] == "mock"
    assert body["ai_available"] is True


def test_register_login_me_and_logout(client: TestClient) -> None:
    _token, headers, data = register_workspace(
        client,
        full_name="Asha Rao",
        email="Asha@Example.com",
        organization_name="Alpha Talent",
    )
    assert data["user"]["email"] == "asha@example.com"
    assert data["role"] == "owner"
    assert data["organization"]["default_currency"] == "INR"

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Duplicate",
            "email": "asha@example.com",
            "password": "StrongPass123",
            "organization_name": "Other Org",
        },
    )
    assert dup.status_code == 409

    # Login succeeds and returns fresh token
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "asha@example.com", "password": "StrongPass123"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"]

    # Wrong password fails
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "asha@example.com", "password": "WrongPassword1"},
    )
    assert bad.status_code == 401

    # /me returns verified workspace context
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["organization"]["name"] == "Alpha Talent"

    # Missing token rejected
    unauth = client.get("/api/v1/auth/me")
    assert unauth.status_code == 401

    # Logout acknowledges and logs audit event
    out = client.post("/api/v1/auth/logout", headers=headers)
    assert out.status_code == 200


def test_cross_tenant_isolation_between_organizations(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Owner A",
        email="owner-a@org-a.example.com",
        organization_name="Org Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Owner B",
        email="owner-b@org-b.example.com",
        organization_name="Org Beta",
    )

    # Org A creates a job, candidate, and application
    job_a = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Secret Org A Role",
            "department": "Engineering",
            "status": "draft",
            "requirements": [{"label": "Python", "importance": "required", "weight": 8}],
        },
    )
    assert job_a.status_code == 201
    job_a_id = job_a.json()["id"]

    cand_a = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Synthetic Candidate A",
            "email": "cand-a@example.com",
            "skills": ["Python"],
            "job_id": job_a_id,
        },
    )
    assert cand_a.status_code == 201
    cand_a_id = cand_a.json()["id"]
    app_a_id = cand_a.json()["applications"][0]["id"]

    # Org B MUST NOT see or modify Org A's records
    assert client.get(f"/api/v1/jobs/{job_a_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/jobs/{job_a_id}", headers=headers_b, json={"title": "Hacked"}
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/jobs/{job_a_id}", headers=headers_b).status_code == 404
    assert client.get("/api/v1/jobs", headers=headers_b).json()["total"] == 0

    assert client.get(f"/api/v1/candidates/{cand_a_id}", headers=headers_b).status_code == 404
    assert client.get("/api/v1/candidates", headers=headers_b).json()["total"] == 0

    assert client.get("/api/v1/applications", headers=headers_b).json()["total"] == 0
    assert (
        client.patch(
            f"/api/v1/applications/{app_a_id}/stage",
            headers=headers_b,
            json={"stage": "rejected"},
        ).status_code
        == 404
    )

    # Org B analytics must reflect zero records
    analytics_b = client.get("/api/v1/analytics/overview", headers=headers_b).json()
    assert analytics_b["total_jobs"] == 0
    assert analytics_b["total_candidates"] == 0
    assert analytics_b["total_applications"] == 0

    # Org A draft job MUST NOT appear on public jobs endpoint
    public_jobs = client.get("/api/v1/public/jobs").json()
    assert public_jobs["total"] == 0
    assert client.get(f"/api/v1/public/jobs/{job_a_id}").status_code == 404
