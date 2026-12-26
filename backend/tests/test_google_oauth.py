from __future__ import annotations

import httpx
import pytest
from app.core.config import Settings
from app.core.exceptions import UnauthorizedError
from app.core.security import create_oauth_state_token
from app.schemas.auth import OnboardingAcceptInviteRequest, OnboardingOrganizationRequest
from app.services.google_oauth_service import GoogleOAuthService
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from tests.conftest import register_workspace


def _mock_google_client(*, email: str, sub: str, verified: bool = True) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        if "oauth2.googleapis.com/token" in str(request.url):
            return httpx.Response(200, json={"access_token": "google-access-token"})
        return httpx.Response(
            200,
            json={
                "sub": sub,
                "email": email,
                "email_verified": verified,
                "name": "Priya Nair",
                "picture": "https://example.com/avatar.png",
            },
        )

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_auth_config_and_unconfigured_oauth_redirect(client: TestClient) -> None:
    cfg = client.get("/api/v1/auth/config")
    assert cfg.status_code == 200
    assert cfg.json()["google_oauth_enabled"] is False

    start = client.get("/api/v1/auth/google/start", follow_redirects=False)
    assert start.status_code == 302
    assert "error=google_not_configured" in start.headers["location"]


def test_google_oauth_first_time_user_onboarding_and_returning_login(
    client: TestClient,
    db_session: Session,
) -> None:
    settings = Settings(
        google_client_id="demo-client-id.apps.googleusercontent.com",
        google_client_secret="demo-secret",
        google_redirect_uri="http://localhost:8000/api/v1/auth/google/callback",
        frontend_url="http://localhost:3000",
    )
    svc = GoogleOAuthService(
        db_session,
        settings=settings,
        http_client=_mock_google_client(email="priya.oauth@example.com", sub="google-sub-123"),
    )

    # First-time user gets redirected to /onboarding
    auth_url = svc.build_authorization_url()
    assert "accounts.google.com/o/oauth2/v2/auth" in auth_url
    state = create_oauth_state_token()
    token, next_path = svc.handle_callback(code="auth-code-1", state=state)
    assert next_path == "/onboarding"

    headers = {"Authorization": f"Bearer {token}"}
    me_onboard = client.get("/api/v1/auth/onboarding/me", headers=headers)
    assert me_onboard.status_code == 200
    assert me_onboard.json()["email"] == "priya.oauth@example.com"
    assert me_onboard.json()["auth_provider"] == "google"

    # Complete workspace onboarding -> owner token
    created = client.post(
        "/api/v1/auth/onboarding/organization",
        headers=headers,
        json={"organization_name": "Priya Talent Lab", "size_band": "1-10"},
    )
    assert created.status_code == 201
    assert created.json()["role"] == "owner"
    assert created.json()["organization"]["name"] == "Priya Talent Lab"

    # Returning Google login goes directly to /dashboard
    token2, next_path2 = svc.handle_callback(code="auth-code-2", state=create_oauth_state_token())
    assert next_path2 == "/dashboard"
    dash_me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token2}"})
    assert dash_me.status_code == 200
    assert dash_me.json()["organization"]["name"] == "Priya Talent Lab"


def test_google_oauth_rejects_bad_state_and_unverified_email(db_session: Session) -> None:
    settings = Settings(google_client_id="cid", google_client_secret="csec")
    svc = GoogleOAuthService(
        db_session,
        settings=settings,
        http_client=_mock_google_client(
            email="unverified@example.com",
            sub="sub-999",
            verified=False,
        ),
    )

    with pytest.raises(UnauthorizedError):
        svc.handle_callback(code="code", state="tampered-state")

    with pytest.raises(UnauthorizedError):
        svc.handle_callback(code="code", state=create_oauth_state_token())


def test_onboarding_accept_invitation_flow(
    client: TestClient,
    db_session: Session,
) -> None:
    _, owner_headers, _ = register_workspace(
        client,
        full_name="Org Owner",
        email="owner.invite@example.com",
        organization_name="Invite Org",
    )
    inv = client.post(
        "/api/v1/members/invitations",
        headers=owner_headers,
        json={"email": "invited.recruiter@example.com", "role": "recruiter"},
    )
    assert inv.status_code == 201
    raw_token = inv.json()["dev_invite_token"]

    settings = Settings(google_client_id="cid", google_client_secret="csec")
    svc = GoogleOAuthService(
        db_session,
        settings=settings,
        http_client=_mock_google_client(
            email="invited.recruiter@example.com",
            sub="sub-invited-1",
        ),
    )
    onboard_token, next_path = svc.handle_callback(code="c1", state=create_oauth_state_token())
    assert next_path == "/onboarding"

    joined = client.post(
        "/api/v1/auth/onboarding/accept-invite",
        headers={"Authorization": f"Bearer {onboard_token}"},
        json=OnboardingAcceptInviteRequest(invite_token=raw_token).model_dump(),
    )
    assert joined.status_code == 200
    assert joined.json()["role"] == "recruiter"
    assert joined.json()["organization"]["name"] == "Invite Org"

    # Re-using the same token must fail
    reuse = client.post(
        "/api/v1/auth/onboarding/accept-invite",
        headers={"Authorization": f"Bearer {onboard_token}"},
        json=OnboardingAcceptInviteRequest(invite_token=raw_token).model_dump(),
    )
    assert reuse.status_code == 400

    # Keep OnboardingOrganizationRequest import check crisp
    req = OnboardingOrganizationRequest(organization_name="Test Org")
    assert req.organization_name == "Test Org"
