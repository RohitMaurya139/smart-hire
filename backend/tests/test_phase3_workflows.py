from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_interview_prep_approval_feedback_and_assistant_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Recruiter A",
        email="p3-a@example.com",
        organization_name="Phase3 Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Recruiter B",
        email="p3-b@example.com",
        organization_name="Phase3 Beta",
    )

    # Create job, candidate, and application in Org A
    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Platform Engineer",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "Python", "importance": "required", "weight": 8},
                {"category": "skill", "label": "Docker", "importance": "preferred", "weight": 4},
            ],
        },
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={"full_name": "Meera Synthetic", "email": "meera.p3@example.com", "job_id": job["id"]},
    ).json()
    app_id = cand["applications"][0]["id"]

    # Schedule interview
    iv_res = client.post(
        "/api/v1/interviews",
        headers=headers_a,
        json={
            "application_id": app_id,
            "round_name": "Technical Round 1",
            "interview_type": "technical",
            "duration_minutes": 45,
            "timezone": "Asia/Kolkata",
        },
    )
    assert iv_res.status_code == 201
    iv_id = iv_res.json()["id"]
    assert "Asia/Kolkata" in iv_res.json()["invitation_draft"]

    # Generate AI draft questions -> MUST start unapproved
    gen = client.post(
        f"/api/v1/interviews/{iv_id}/generate-questions",
        headers=headers_a,
        json={"difficulty": "medium", "count": 4},
    )
    assert gen.status_code == 200
    qs = gen.json()["questions"]
    assert len(qs) == 4
    assert all(q["is_approved"] is False for q in qs)

    # Approve one question
    q_id = qs[0]["id"]
    upd = client.patch(
        f"/api/v1/interviews/{iv_id}/questions/{q_id}",
        headers=headers_a,
        json={"is_approved": True},
    )
    assert upd.status_code == 200
    assert upd.json()["questions"][0]["is_approved"] is True

    # Submit independent human interviewer feedback
    fb = client.post(
        f"/api/v1/interviews/{iv_id}/feedback",
        headers=headers_a,
        json={
            "strengths": "Clear system thinking",
            "concerns": "Confirm Docker networking depth",
            "recommendation": "advance",
        },
    )
    assert fb.status_code == 200
    assert len(fb.json()["feedback_entries"]) == 1

    # Cross-tenant isolation on interviews
    assert client.get(f"/api/v1/interviews/{iv_id}", headers=headers_b).status_code == 404

    # Recruiter assistant scoped strictly per tenant
    chat_a = client.post(
        "/api/v1/assistant/chat",
        headers=headers_a,
        json={"message": "Summarize our hiring pipeline"},
    )
    assert chat_a.status_code == 200
    assert "Phase3 Alpha" in chat_a.json()["reply"]
    assert "1 active job" in chat_a.json()["reply"]

    chat_b = client.post(
        "/api/v1/assistant/chat",
        headers=headers_b,
        json={"message": "Summarize our hiring pipeline"},
    )
    assert "0 active job" in chat_b.json()["reply"]

    # Policy guardrail blocks autonomous write/reject intent
    reject_req = client.post(
        "/api/v1/assistant/chat",
        headers=headers_a,
        json={"message": "Reject this candidate automatically"},
    )
    assert reject_req.status_code == 200
    assert reject_req.json()["requires_confirmation"] is True

    # JD drafting returns structured requirements & inclusive language flag
    jd = client.post(
        "/api/v1/assistant/draft-job",
        headers=headers_a,
        json={
            "title": "Rockstar Backend Engineer",
            "notes": "Looking for a young team player",
            "skills_hint": ["Python", "FastAPI"],
        },
    )
    assert jd.status_code == 200
    notes = " ".join(jd.json()["inclusive_language_notes"]).lower()
    assert "buzzwords" in notes or "age" in notes

    # Side-by-side comparison matrix
    cmp_res = client.get(f"/api/v1/assistant/compare?job_id={job['id']}", headers=headers_a)
    assert cmp_res.status_code == 200
    assert len(cmp_res.json()) == 1
    assert (
        client.get(f"/api/v1/assistant/compare?job_id={job['id']}", headers=headers_b).status_code
        == 404
    )
