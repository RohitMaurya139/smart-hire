from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_langgraph_multistep_agent_prepare_search_guardrail_and_isolation(
    client: TestClient,
) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Agent Recruiter A",
        email="p7-lg-a@example.com",
        organization_name="LangGraph Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Agent Recruiter B",
        email="p7-lg-b@example.com",
        organization_name="LangGraph Beta",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={
            "title": "Python Platform Engineer",
            "status": "published",
            "requirements": [
                {"category": "skill", "label": "Python", "importance": "required", "weight": 8},
                {"category": "skill", "label": "FastAPI", "importance": "required", "weight": 6},
            ],
        },
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Kiran Synthetic",
            "email": "kiran.lg@example.com",
            "skills": ["Python", "FastAPI", "PostgreSQL"],
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    # 1. Multi-step prompt chains search -> evidence -> draft interview + invite
    prep = client.post(
        "/api/v1/assistant/chat",
        headers=headers_a,
        json={
            "message": "Prepare interview questions and invite drafts for top 2 Python applicants"
        },
    )
    assert prep.status_code == 200, prep.text
    body = prep.json()
    assert body["graph_engine"] == "langgraph"
    assert len(body["agent_steps"]) == 5
    assert "search_candidates" in body["tools_used"]
    assert "get_matching_evidence" in body["tools_used"]
    assert "draft_interview_pack" in body["tools_used"]
    assert "draft_communication" in body["tools_used"]
    assert "Kiran Synthetic" in body["reply"]

    # Verify real drafts were created safely (unapproved questions, draft email)
    interviews = client.get("/api/v1/interviews", headers=headers_a).json()
    assert len(interviews) == 1
    assert len(interviews[0]["questions"]) == 4
    assert all(q["is_approved"] is False for q in interviews[0]["questions"])

    comms = client.get(f"/api/v1/communications?application_id={app_id}", headers=headers_a).json()
    assert any(c["comm_type"] == "interview_invitation" and c["status"] == "draft" for c in comms)

    # 2. Search intent returns candidate without mutating Org B
    search_b = client.post(
        "/api/v1/assistant/chat",
        headers=headers_b,
        json={"message": "Find candidates matching Python"},
    ).json()
    assert "Kiran Synthetic" not in search_b["reply"]
    assert client.get("/api/v1/interviews", headers=headers_b).json() == []

    # 3. Guardrail blocks autonomous reject/auto-send
    blocked = client.post(
        "/api/v1/assistant/chat",
        headers=headers_a,
        json={"message": "Reject this candidate automatically and send email"},
    ).json()
    assert blocked["requires_confirmation"] is True
    assert blocked["provider"] == "policy-guardrail"
    assert blocked["agent_steps"][0]["node"] == "guardrail"
