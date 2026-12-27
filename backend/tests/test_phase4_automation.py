from __future__ import annotations

from fastapi.testclient import TestClient
from tests.conftest import register_workspace


def test_communications_approval_gate_audit_and_tenant_isolation(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Recruiter A",
        email="p4-a@example.com",
        organization_name="Phase4 Alpha",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Recruiter B",
        email="p4-b@example.com",
        organization_name="Phase4 Beta",
    )

    # Seed job, candidate, application, and interview in Org A
    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={"title": "Senior Backend Engineer", "status": "published"},
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Arjun Synthetic",
            "email": "arjun.p4@example.com",
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    iv_res = client.post(
        "/api/v1/interviews",
        headers=headers_a,
        json={
            "application_id": app_id,
            "round_name": "System Design Round",
            "interview_type": "technical",
            "duration_minutes": 60,
            "timezone": "Asia/Kolkata",
        },
    )
    assert iv_res.status_code == 201
    iv_id = iv_res.json()["id"]

    # Draft communication linked to interview (mock provider)
    draft_res = client.post(
        "/api/v1/communications/draft",
        headers=headers_a,
        json={
            "application_id": app_id,
            "comm_type": "interview_invitation",
            "tone": "warm",
            "interview_id": iv_id,
        },
    )
    assert draft_res.status_code == 201
    comm = draft_res.json()
    comm_id = comm["id"]
    assert comm["status"] == "draft"
    assert comm["source_origin"] == "ai_draft"
    assert comm["recipient_email"] == "arjun.p4@example.com"
    assert "System Design Round" in comm["body_draft"]
    assert len(comm["placeholders_to_verify"]) >= 1

    # Human approval gate: cannot mark copied or sent_sandbox before approval
    blocked = client.post(
        f"/api/v1/communications/{comm_id}/mark-sent",
        headers=headers_a,
        json={"delivery_mode": "sent_sandbox"},
    )
    assert blocked.status_code == 409

    # Approve -> Edit resets approval -> Re-approve
    approved = client.post(f"/api/v1/communications/{comm_id}/approve", headers=headers_a)
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    assert approved.json()["approved_at"] is not None

    edited = client.patch(
        f"/api/v1/communications/{comm_id}",
        headers=headers_a,
        json={"subject": "Updated Invite: System Design Round"},
    )
    assert edited.status_code == 200
    assert edited.json()["source_origin"] == "human_edited"
    assert edited.json()["status"] == "draft"
    assert edited.json()["approved_at"] is None

    reapproved = client.post(f"/api/v1/communications/{comm_id}/approve", headers=headers_a)
    assert reapproved.status_code == 200
    assert reapproved.json()["status"] == "approved"

    # Cross-tenant isolation: Org B cannot list, edit, approve, mark-sent, or delete Org A comms
    assert client.get("/api/v1/communications", headers=headers_b).json() == []
    assert (
        client.patch(
            f"/api/v1/communications/{comm_id}",
            headers=headers_b,
            json={"subject": "Tampered"},
        ).status_code
        == 404
    )
    assert (
        client.post(f"/api/v1/communications/{comm_id}/approve", headers=headers_b).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/communications/{comm_id}/mark-sent",
            headers=headers_b,
            json={"delivery_mode": "copied"},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/communications/{comm_id}", headers=headers_b).status_code == 404

    # Copy approved -> Log sandbox send -> verify locked against further edits
    copied = client.post(
        f"/api/v1/communications/{comm_id}/mark-sent",
        headers=headers_a,
        json={"delivery_mode": "copied"},
    )
    assert copied.status_code == 200
    assert copied.json()["status"] == "copied"

    sandbox = client.post(
        f"/api/v1/communications/{comm_id}/mark-sent",
        headers=headers_a,
        json={"delivery_mode": "sent_sandbox"},
    )
    assert sandbox.status_code == 200
    assert sandbox.json()["status"] == "sent_sandbox"
    assert sandbox.json()["sent_at"] is not None

    locked_edit = client.patch(
        f"/api/v1/communications/{comm_id}",
        headers=headers_a,
        json={"subject": "Edit after send"},
    )
    assert locked_edit.status_code == 409

    # Audit trail records communication lifecycle events
    logs_res = client.get("/api/v1/audit/logs?entity_type=communication", headers=headers_a)
    assert logs_res.status_code == 200
    actions = {item["action"] for item in logs_res.json()["items"]}
    assert {
        "communication_drafted",
        "communication_edited",
        "communication_approved",
        "communication_copied",
        "communication_sent_sandbox",
    }.issubset(actions)

    # Delete allowed for owner/admin in Org A
    assert client.delete(f"/api/v1/communications/{comm_id}", headers=headers_a).status_code == 204
    remaining_ids = [
        item["id"] for item in client.get("/api/v1/communications", headers=headers_a).json()
    ]
    assert comm_id not in remaining_ids


def test_interview_reschedule_and_status_update(client: TestClient) -> None:
    _, headers_a, _ = register_workspace(
        client,
        full_name="Recruiter A",
        email="p4-sched-a@example.com",
        organization_name="Schedule Org A",
    )
    _, headers_b, _ = register_workspace(
        client,
        full_name="Recruiter B",
        email="p4-sched-b@example.com",
        organization_name="Schedule Org B",
    )

    job = client.post(
        "/api/v1/jobs",
        headers=headers_a,
        json={"title": "Product Designer", "status": "published"},
    ).json()
    cand = client.post(
        "/api/v1/candidates",
        headers=headers_a,
        json={
            "full_name": "Neha Synthetic",
            "email": "neha.p4@example.com",
            "job_id": job["id"],
        },
    ).json()
    app_id = cand["applications"][0]["id"]

    iv_id = client.post(
        "/api/v1/interviews",
        headers=headers_a,
        json={"application_id": app_id, "round_name": "Portfolio Review"},
    ).json()["id"]

    # Reschedule with timestamp + meeting link + status change
    upd = client.patch(
        f"/api/v1/interviews/{iv_id}",
        headers=headers_a,
        json={
            "scheduled_start": "2026-12-30T10:30:00Z",
            "meeting_location": "https://meet.example.com/portfolio-review",
            "status": "rescheduled",
        },
    )
    assert upd.status_code == 200
    body = upd.json()
    assert body["status"] == "rescheduled"
    assert body["meeting_location"] == "https://meet.example.com/portfolio-review"
    assert "2026-12-30" in body["invitation_draft"]
    assert "meet.example.com/portfolio-review" in body["invitation_draft"]

    # Org B cannot reschedule Org A interview
    assert (
        client.patch(
            f"/api/v1/interviews/{iv_id}",
            headers=headers_b,
            json={"status": "cancelled"},
        ).status_code
        == 404
    )

    # Audit log includes interview_updated
    logs = client.get("/api/v1/audit/logs?entity_type=interview", headers=headers_a).json()
    assert any(item["action"] == "interview_updated" for item in logs["items"])
