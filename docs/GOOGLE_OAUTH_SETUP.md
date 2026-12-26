# Google OAuth Setup Guide — HireFlow AI

> **Implementation Choice:** Direct **Google OAuth 2.0 Authorization Code Flow** handled securely inside the existing FastAPI backend (see `ADR-011` in `docs/DECISIONS.md`).
> **Cost:** **₹0** — Google Cloud OAuth consent screen & Web Client IDs are free. **Do NOT enable billing.**
> **Security Rule:** `GOOGLE_CLIENT_SECRET` lives strictly in backend `.env`. Never expose it in `frontend/` or commit `.env` to Git.

---

## 1. Architecture Flow

1. User clicks **Continue with Google** on `/login` or `/register`.
2. Frontend navigates to `GET /api/v1/auth/google/start` (backend generates a signed, short-lived CSRF `state` token and redirects `302` to Google's authorization endpoint).
3. User approves sign-in on Google (HireFlow AI **never** sees or collects Google passwords).
4. Google redirects back to `GET /api/v1/auth/google/callback?code=...&state=...`.
5. Backend verifies `state`, exchanges `code` server-to-server using `GOOGLE_CLIENT_SECRET`, verifies Google's ID token / userinfo (`email_verified == true`), and:
   - **Existing user with workspace:** issues HireFlow JWT & redirects to `/auth/callback?token=...&next=/dashboard`.
   - **First-time user (no workspace yet):** creates verified user account, issues an onboarding-scoped JWT, & redirects to `/auth/callback?token=...&next=/onboarding`.
6. `/auth/callback` stores the verified session, fetches `/api/v1/auth/me`, and routes the user cleanly to `/onboarding` or `/dashboard`.
7. **Logout** clears the session token, records an audit event, and returns the user to the public landing page (`/`).

---

## 2. Google Cloud Console Configuration Steps

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create or select a project (e.g., `hireflow-ai-dev`). **Skip any billing prompts — billing is NOT required.**
2. Navigate to **APIs & Services → OAuth consent screen** (or **Google Auth Platform**):
   - User Type: **External** (for testing across personal Gmail/Workspace accounts).
   - App name: `HireFlow AI`
   - User support email & developer contact email: your email.
   - Scopes: add `openid`, `.../auth/userinfo.email`, `.../auth/userinfo.profile`.
   - Test users (while in Testing mode): add your own Google account(s) for local dev.
3. Navigate to **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Web application**
   - Name: `HireFlow AI Local Web`
   - **Authorized JavaScript origins:**
     - Local dev: `http://localhost:3000`
     - Production (later): `https://<your-deployed-frontend-domain>`
   - **Authorized redirect URIs:**
     - Local dev callback: `http://localhost:8000/api/v1/auth/google/callback`
     - Production callback (later): `https://<your-deployed-backend-domain>/api/v1/auth/google/callback`
4. Copy the generated **Client ID** and **Client Secret** into your local backend `.env` (never commit `.env`!).

---

## 3. Environment Variables (`.env`)

```dotenv
# Backend OAuth configuration (NEVER prefix with NEXT_PUBLIC_)
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback
FRONTEND_URL=http://localhost:3000
```

When `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are left blank:
- `/api/v1/auth/google/start` gracefully redirects back to `/login?error=google_not_configured` (never fakes login!).
- `/api/v1/auth/config` reports `{"google_oauth_enabled": false}` so the UI shows an honest setup note while keeping the real OAuth button visible.
- Standard local email/password login (e.g., synthetic demo account from `scripts/seed_dev.py`) continues working for keyless testing.

---

## 4. Production Security Hardening Checklist (Before Public Launch)

- [ ] Move OAuth consent screen from **Testing** to **Published** (after adding live Privacy Policy `/privacy` & Terms `/terms` URLs).
- [ ] Enforce `https://` redirect URIs and `FRONTEND_URL`.
- [ ] Migrate JWT delivery from URL fragment/localStorage to `HttpOnly`, `Secure`, `SameSite=Lax` cookies with CSRF token protection (tracked in `SECURITY_PRIVACY.md`).
- [ ] Rotate `JWT_SECRET_KEY` to a cryptographically strong 64-byte random secret.
