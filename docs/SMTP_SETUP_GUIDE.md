# SMTP Email Setup Guide — SmartHire (₹0 Free Setup)

> **Purpose:** Configure 1-click real email delivery in SmartHire using free SMTP (recommended: **Gmail App Password**) with zero paid email SaaS.
> **Default Safety:** SmartHire defaults to `EMAIL_BACKEND=sandbox`, which never sends external emails. Real emails are dispatched **only** when `EMAIL_BACKEND=smtp` **and** a human clicks **Approve Draft** → **Send Email (SMTP)** inside `/dashboard/communications`.

---

## 1. Where to Put SMTP Settings

All SMTP settings are **backend-only** and belong in your root `.env` file:

```text
hireflow-ai/.env
```

> **Security Rules:**
> - **Never** put `SMTP_PASSWORD` or any SMTP credential in `frontend/` or `frontend/.env.local`.
> - **Never** commit `.env` to Git (`.gitignore` already excludes it).
> - Keep placeholder values only in `.env.example`.
> - Automated tests (`backend/tests/conftest.py`) always force `EMAIL_BACKEND=sandbox`, so running `pytest` never sends real emails.

---

## 2. Step-by-Step: Gmail App Password (Recommended Free Option)

> **Important:** Google does **not** allow your normal Gmail login password for SMTP. You must create a **16-character App Password**.

### Step 1 — Open Your Google Account Security Settings
1. Sign in to the Gmail account you want to send emails from.
2. Go to [https://myaccount.google.com/security](https://myaccount.google.com/security).

### Step 2 — Turn On 2-Step Verification (Required)
1. Under **How you sign in to Google**, click **2-Step Verification**.
2. Follow the prompts to enable it (phone/authenticator app).
   *(If 2-Step Verification is already ON, skip to Step 3.)*

### Step 3 — Generate an App Password for SmartHire
1. Go directly to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
   *(or search **"App passwords"** inside the Google Account search bar).*
2. Enter an app name such as **`SmartHire`**.
3. Click **Create**.
4. Google shows a **16-character password** grouped in 4 blocks (e.g. `abcd efgh ijkl mnop`).
5. **Copy it immediately** (Google won't show it again) and **remove all spaces** → `abcdefghijklmnop`.

### Step 4 — Add Credentials to Your Root `.env` File
Open `hireflow-ai/.env` and update (or add) these lines:

```env
EMAIL_BACKEND=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=yourname@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
SMTP_FROM_EMAIL=yourname@gmail.com
SMTP_FROM_NAME=SmartHire
SMTP_USE_TLS=true
```

### Step 5 — Restart the FastAPI Backend
`Settings` loads `.env` at startup, so restart `uvicorn`:

```powershell
# Stop the running uvicorn window with Ctrl+C, then restart:
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000
```

### Step 6 — Verify in SmartHire UI
1. Open [http://localhost:3000/dashboard/communications](http://localhost:3000/dashboard/communications).
2. Confirm the top banner turns green and reads:
   > **`Live SMTP enabled (yourname@gmail.com). Human approval is strictly required before every send.`**
3. **Safe test:** Create a synthetic test candidate using **your own email address** (or draft a message to yourself), edit the placeholders, click **Approve Draft**, then click **Send Email (SMTP)**.
4. Check your inbox (and spam folder on the first test send).
5. You should see the email appear as **`SmartHire <yourname@gmail.com>`** and the draft status badge change to **`Sent`** (recorded in the organization audit log).

---

## 3. Reference: Every Environment Variable Explained

| Variable | Example | Description |
|---|---|---|
| `EMAIL_BACKEND` | `smtp` *(or `sandbox`)* | Controls delivery mode. `sandbox` logs locally without sending; `smtp` enables real sending. |
| `SMTP_HOST` | `smtp.gmail.com` | Outgoing SMTP mail server hostname. |
| `SMTP_PORT` | `587` | TLS submission port (`587` for STARTTLS). |
| `SMTP_USERNAME` | `yourname@gmail.com` | Full login email/username for your SMTP account. |
| `SMTP_PASSWORD` | `abcdefghijklmnop` | 16-char Google App Password **without spaces** (never your normal login password). |
| `SMTP_FROM_EMAIL` | `yourname@gmail.com` | Sender address shown to recipients. With Gmail, keep identical to `SMTP_USERNAME`. |
| `SMTP_FROM_NAME` | `SmartHire` | Friendly display name shown beside the sender address. |
| `SMTP_USE_TLS` | `true` | Enables encrypted `STARTTLS` before authentication (`true` recommended for port `587`). |

---

## 4. Other Free SMTP Providers (Optional Alternatives)

| Provider | Host | Port | TLS | Notes |
|---|---|---|---|---|
| **Gmail** *(recommended for dev)* | `smtp.gmail.com` | `587` | `true` | Requires 2-Step Verification + App Password. Free personal accounts allow ~500 emails/day (limits vary by account). |
| **Brevo (formerly Sendinblue)** | `smtp-relay.brevo.com` | `587` | `true` | Verify current free daily cap before using; great for a custom domain sender. |
| **Zoho Mail** | `smtp.zoho.in` *(or `.com`)* | `587` | `true` | Check region-specific host and enable App Password if 2FA is active. |

---

## 5. Troubleshooting

| Symptom / Error | Cause & Fix |
|---|---|
| Banner still says **`Local sandbox mode`** | Make sure `EMAIL_BACKEND=smtp` has no quotes/trailing spaces, all 4 required values (`SMTP_HOST`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`) are non-empty, and **restart `uvicorn`**. |
| `SMTP authentication failed. Verify SMTP_USERNAME and App Password.` | You likely pasted your regular Gmail password, kept spaces in the App Password, or forgot to enable 2-Step Verification. Generate a fresh 16-char App Password and paste without spaces. |
| `SMTP delivery failed (TimeoutError / OSError)` | Firewall, corporate Wi-Fi, or ISP may block port `587`. Check `SMTP_HOST` spelling and retry on a standard network. |
| **Send Email (SMTP)** button is disabled | SmartHire enforces a strict human-in-the-loop gate. Click **Approve Draft** first; editing a draft resets approval and requires re-approving. |
| Candidate never received the email | Verify the candidate's email address, check their Spam/Promotions tab, and confirm the status badge on `/dashboard/communications` shows **`Sent`** (not `Sent Sandbox` or `Failed`). |
| Want to pause real sending instantly | Change `EMAIL_BACKEND=sandbox` in `.env` and restart `uvicorn`. |

---

## 6. How SmartHire Protects Your Credentials & Candidates

- **No secret exposure:** `GET /api/v1/communications/email-config` returns only `{ email_backend, smtp_configured, from_email }` — never `SMTP_PASSWORD` or `SMTP_USERNAME` separately.
- **Sanitized errors & logs:** Failed SMTP logins store a generic message (`SMTP authentication failed...`) — never raw passwords, tokens, or email bodies.
- **Human-in-the-loop guarantee:** Autopilot and the LangGraph agent only create `draft` messages. SmartHire returns `409 Conflict` if any send request targets an unapproved draft.
- **To revoke access anytime:** Visit [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) and click the trash icon next to **`SmartHire`**.
