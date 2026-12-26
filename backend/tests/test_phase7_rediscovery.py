from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_semantic_talent_rediscovery_ranking_exclusion_and_isolation(
    client: TestClient,
) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Talent Lead A",
        email="p7-rd-a@example.com",
        organization_name="Rediscovery Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Talent Lead B",
        email="p7-rd-b@example.com",
        organization_name="Rediscovery Beta",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Python FastAPI Engineer",
            "status": "published",
            "description": "Build Python FastAPI PostgreSQL services",
            "requirements": [
                {"category": "skill", "label": "Python", "importance": "required", "weight": 8},
                {"category": "skill", "label": "FastAPI", "importance": "required", "weight": 8},
                {
                    "category": "skill",
                    "label": "PostgreSQL",
                    "importance": "preferred",
                    "weight": 5,
                },
            ],
        },
    ).json()

    # Already applied -> must be excluded from rediscovery
    client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Already Applied",
            "email": "applied.rd@example.com",
            "current_title": "Python FastAPI Engineer",
            "skills": ["Python", "FastAPI", "PostgreSQL"],
            "job_id": job["id"],
        },
    )
    # Strong past candidate NOT yet applied to this job
    client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Strong Match Past",
            "email": "strong.rd@example.com",
            "current_title": "Python FastAPI Engineer",
            "skills": ["Python", "FastAPI", "PostgreSQL"],
        },
    )
    # Unrelated candidate
    client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Unrelated Designer",
            "email": "design.rd@example.com",
            "current_title": "Graphic Illustrator",
            "skills": ["Photoshop", "InDesign"],
        },
    )
    # Candidate in Org B -> must NEVER leak
    client.post(
        "/api/v1/candidates",
        headers=headers_b,
        json={
            "full_name": "Org B Secret Engineer",
            "email": "secret.rd@example.com",
            "current_title": "Python FastAPI Engineer",
            "skills": ["Python", "FastAPI"],
        },
    )

    res = client.get(f"/api/v1/jobs/{job['id']}/rediscover-candidates", headers=headers_a)
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["provider"] == "mock"
    assert body["candidates_evaluated"] == 2
    names = [r["full_name"] for r in body["results"]]
    assert "Already Applied" not in names
    assert "Org B Secret Engineer" not in names
    assert names[0] == "Strong Match Past"
    assert body["results"][0]["similarity_score"] > body["results"][1]["similarity_score"]
    assert set(body["results"][0]["shared_skills"]) == {"Python", "FastAPI", "PostgreSQL"}

    # Audit log recorded
    logs = client.get("/api/v1/audit/logs?entity_type=job", headers=headers_a).json()
    assert any(item["action"] == "talent_rediscovery_run" for item in logs["items"])

    # Cross-tenant isolation: Org B gets 404 on Org A job
    assert (
        client.get(f"/api/v1/jobs/{job['id']}/rediscover-candidates", headers=headers_b).status_code
        == 404
    )
