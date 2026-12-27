"use client";

import React, { useEffect, useState } from "react";
import { Mail, Send, ShieldCheck } from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  Field,
  Input,
  PageLoader,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { ApiError, apiRequest } from "@/lib/api";
import type { OrganizationSummary } from "@/types/api";

interface TestEmailResult {
  ok: boolean;
  status: string;
  mode: string;
  from_name: string;
  from_email: string | null;
  reply_to: string | null;
  error_summary: string | null;
}

export default function SettingsPage() {
  const { context, refresh } = useAuth();
  const isAdmin = context?.role === "owner" || context?.role === "admin";

  const [name, setName] = useState("");
  const [industry, setIndustry] = useState("");
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [currency, setCurrency] = useState("INR");
  const [retentionDays, setRetentionDays] = useState("365");
  const [autopilotEnabled, setAutopilotEnabled] = useState(true);

  // Email sender identity & optional encrypted per-workspace custom SMTP
  const [emailSenderName, setEmailSenderName] = useState("");
  const [emailReplyTo, setEmailReplyTo] = useState("");
  const [customSmtpEnabled, setCustomSmtpEnabled] = useState(false);
  const [customSmtpHost, setCustomSmtpHost] = useState("smtp.gmail.com");
  const [customSmtpPort, setCustomSmtpPort] = useState("587");
  const [customSmtpUsername, setCustomSmtpUsername] = useState("");
  const [customSmtpPassword, setCustomSmtpPassword] = useState("");
  const [customSmtpPasswordSet, setCustomSmtpPasswordSet] = useState(false);
  const [clearSavedPassword, setClearSavedPassword] = useState(false);
  const [customSmtpFromEmail, setCustomSmtpFromEmail] = useState("");
  const [customSmtpUseTls, setCustomSmtpUseTls] = useState(true);

  const [testToEmail, setTestToEmail] = useState("");
  const [testingEmail, setTestingEmail] = useState(false);
  const [testResult, setTestResult] = useState<TestEmailResult | null>(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const hydrate = (org: OrganizationSummary) => {
    setName(org.name);
    setIndustry(org.industry ?? "");
    setTimezone(org.default_timezone);
    setCurrency(org.default_currency);
    setRetentionDays(String(org.retention_days));
    setAutopilotEnabled(org.autopilot_enabled ?? true);
    setEmailSenderName(org.email_sender_name ?? "");
    setEmailReplyTo(org.email_reply_to ?? "");
    setCustomSmtpEnabled(Boolean(org.custom_smtp_enabled));
    setCustomSmtpHost(org.custom_smtp_host ?? "smtp.gmail.com");
    setCustomSmtpPort(String(org.custom_smtp_port ?? 587));
    setCustomSmtpUsername(org.custom_smtp_username ?? "");
    setCustomSmtpPassword("");
    setCustomSmtpPasswordSet(Boolean(org.custom_smtp_password_set));
    setClearSavedPassword(false);
    setCustomSmtpFromEmail(org.custom_smtp_from_email ?? "");
    setCustomSmtpUseTls(org.custom_smtp_use_tls ?? true);
  };

  useEffect(() => {
    apiRequest<OrganizationSummary>("/organizations/current")
      .then((org) => hydrate(org))
      .catch((err: unknown) =>
        setError(
          err instanceof Error ? err.message : "Failed to load settings."
        )
      )
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (context?.user.email && !testToEmail) {
      setTestToEmail(context.user.email);
    }
  }, [context?.user.email, testToEmail]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    setTestResult(null);
    try {
      const body: Record<string, unknown> = {
        name,
        industry: industry || null,
        default_timezone: timezone,
        default_currency: currency.toUpperCase(),
        retention_days: Number(retentionDays),
        autopilot_enabled: autopilotEnabled,
        email_sender_name: emailSenderName.trim(),
        custom_smtp_enabled: customSmtpEnabled,
        custom_smtp_host: customSmtpHost.trim(),
        custom_smtp_port: Number(customSmtpPort) || 587,
        custom_smtp_username: customSmtpUsername.trim(),
        custom_smtp_use_tls: customSmtpUseTls,
      };
      if (emailReplyTo.trim()) {
        body.email_reply_to = emailReplyTo.trim();
      } else {
        body.clear_email_reply_to = true;
      }
      if (customSmtpFromEmail.trim()) {
        body.custom_smtp_from_email = customSmtpFromEmail.trim();
      } else {
        body.clear_custom_smtp_from_email = true;
      }
      if (clearSavedPassword) {
        body.clear_custom_smtp_password = true;
      } else if (customSmtpPassword.trim()) {
        body.custom_smtp_password = customSmtpPassword.trim();
      }

      const updated = await apiRequest<OrganizationSummary>(
        "/organizations/current",
        { method: "PATCH", body }
      );
      hydrate(updated);
      await refresh();
      setFeedback("Organization and email sender settings saved.");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to save settings."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleSendTestEmail = async () => {
    if (!testToEmail.trim()) return;
    setTestingEmail(true);
    setError(null);
    setTestResult(null);
    try {
      const res = await apiRequest<TestEmailResult>(
        "/organizations/current/email/test",
        { method: "POST", body: { to_email: testToEmail.trim() } }
      );
      setTestResult(res);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Test email request failed."
      );
    } finally {
      setTestingEmail(false);
    }
  };

  if (loading) return <PageLoader label="Loading settings..." />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
          Settings
        </h1>
        <p className="mt-0.5 text-sm text-[#63716A]">
          Configure workspace defaults, localization, candidate data retention,
          and outbound email sender identity.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      <form onSubmit={(e) => void handleSave(e)} className="max-w-3xl space-y-6">
        <Card className="space-y-4 p-6">
          <h2 className="text-sm font-semibold text-[#172923]">
            Workspace Profile &amp; Autopilot
          </h2>
          <Field label="Organization name" required>
            <Input
              required
              disabled={!isAdmin}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </Field>
          <Field label="Industry">
            <Input
              disabled={!isAdmin}
              value={industry}
              onChange={(e) => setIndustry(e.target.value)}
            />
          </Field>
          <div className="grid gap-4 sm:grid-cols-3">
            <Field label="Default timezone">
              <Input
                disabled={!isAdmin}
                value={timezone}
                onChange={(e) => setTimezone(e.target.value)}
              />
            </Field>
            <Field label="Currency">
              <Input
                disabled={!isAdmin}
                maxLength={8}
                value={currency}
                onChange={(e) => setCurrency(e.target.value)}
              />
            </Field>
            <Field
              label="Retention (days)"
              hint="30–3650 days privacy policy."
            >
              <Input
                type="number"
                min={30}
                max={3650}
                disabled={!isAdmin}
                value={retentionDays}
                onChange={(e) => setRetentionDays(e.target.value)}
              />
            </Field>
          </div>
          <div className="rounded-xl border border-[#E1E6DF] bg-[#EAF0E9]/45 p-4">
            <label className="flex cursor-pointer items-start gap-3">
              <input
                type="checkbox"
                disabled={!isAdmin}
                checked={autopilotEnabled}
                onChange={(e) => setAutopilotEnabled(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-[#CED5CC] accent-[#173B32]"
              />
              <span className="space-y-0.5 text-sm">
                <span className="block font-semibold text-[#172923]">
                  Event-Driven Autopilot Pipeline
                </span>
                <span className="block text-xs text-[#63716A]">
                  Automatically prepare matching evidence, draft interview rounds
                  &amp; gap-based questions, onboarding checklists, and editable
                  email drafts on every application and stage change. Human
                  approval is always required before sending emails or making
                  hiring decisions.
                </span>
              </span>
            </label>
          </div>
        </Card>

        <Card className="space-y-4 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Mail className="h-4 w-4 text-[#173B32]" />
              <h2 className="text-sm font-semibold text-[#172923]">
                Email Sender Identity &amp; Custom SMTP
              </h2>
            </div>
            <Badge tone={customSmtpEnabled && customSmtpPasswordSet ? "green" : "neutral"}>
              {customSmtpEnabled && customSmtpPasswordSet
                ? "Custom SMTP Ready"
                : "Using Platform Default / Sandbox"}
            </Badge>
          </div>
          <p className="text-xs leading-relaxed text-[#63716A]">
            Set your company&apos;s display name and Reply-To email so candidate
            replies always land in your HR inbox. Enable optional Custom SMTP to
            send directly from your own company or Gmail address (passwords are
            encrypted at rest and never exposed back to the browser).
          </p>

          <div className="grid gap-4 sm:grid-cols-2">
            <Field
              label="Sender display name"
              hint="Defaults to your organization name if blank."
            >
              <Input
                disabled={!isAdmin}
                placeholder={name || "Newgen Technology Hiring Team"}
                value={emailSenderName}
                onChange={(e) => setEmailSenderName(e.target.value)}
              />
            </Field>
            <Field
              label="Reply-To email"
              hint="Candidate replies go straight to this inbox."
            >
              <Input
                type="email"
                disabled={!isAdmin}
                placeholder="hr@yourcompany.com"
                value={emailReplyTo}
                onChange={(e) => setEmailReplyTo(e.target.value)}
              />
            </Field>
          </div>

          {!isAdmin ? (
            <div className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/70 p-4 text-xs text-[#63716A]">
              <span className="font-semibold text-[#172923]">
                Restricted to Owner &amp; Admin:{" "}
              </span>
              Only workspace Owners and Admins can view or configure Custom SMTP
              credentials (host, port, email, and password).
            </div>
          ) : (
            <div className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/70 p-4">
              <label className="flex cursor-pointer items-start gap-3">
                <input
                  type="checkbox"
                  checked={customSmtpEnabled}
                  onChange={(e) => setCustomSmtpEnabled(e.target.checked)}
                  className="mt-0.5 h-4 w-4 rounded border-[#CED5CC] accent-[#173B32]"
                />
                <span className="space-y-0.5 text-sm">
                  <span className="block font-semibold text-[#172923]">
                    Send from my own SMTP account (Custom SMTP)
                  </span>
                  <span className="block text-xs text-[#63716A]">
                    Supports Gmail / Google Workspace App Passwords, Zoho Mail,
                    Microsoft 365, or any SMTP server.
                  </span>
                </span>
              </label>

              {customSmtpEnabled && (
                <div className="mt-4 space-y-4 border-t border-[#E1E6DF] pt-4">
                  <div className="grid gap-4 sm:grid-cols-3">
                    <div className="sm:col-span-2">
                      <Field label="SMTP host" required>
                        <Input
                          placeholder="smtp.gmail.com"
                          value={customSmtpHost}
                          onChange={(e) => setCustomSmtpHost(e.target.value)}
                        />
                      </Field>
                    </div>
                    <Field label="Port" hint="587 (TLS) or 465 (SSL)">
                      <Input
                        type="number"
                        min={1}
                        max={65535}
                        value={customSmtpPort}
                        onChange={(e) => setCustomSmtpPort(e.target.value)}
                      />
                    </Field>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2">
                    <Field label="SMTP username" required>
                      <Input
                        placeholder="hr@yourcompany.com"
                        value={customSmtpUsername}
                        onChange={(e) => setCustomSmtpUsername(e.target.value)}
                      />
                    </Field>
                    <Field
                      label="From email"
                      hint="Usually matches your SMTP username."
                    >
                      <Input
                        type="email"
                        placeholder="hr@yourcompany.com"
                        value={customSmtpFromEmail}
                        onChange={(e) => setCustomSmtpFromEmail(e.target.value)}
                      />
                    </Field>
                  </div>

                  <Field
                    label="SMTP password / App Password"
                    hint={
                      customSmtpPasswordSet
                        ? "Encrypted password is saved. Leave blank to keep it unchanged."
                        : "For Gmail, generate a 16-character App Password (never use your main password)."
                    }
                  >
                    <Input
                      type="password"
                      autoComplete="new-password"
                      disabled={clearSavedPassword}
                      placeholder={
                        customSmtpPasswordSet
                          ? "•••••••• (saved — leave blank to keep)"
                          : "Enter SMTP / App Password"
                      }
                      value={customSmtpPassword}
                      onChange={(e) => setCustomSmtpPassword(e.target.value)}
                    />
                  </Field>

                  <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-[#63716A]">
                    <label className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={customSmtpUseTls}
                        onChange={(e) => setCustomSmtpUseTls(e.target.checked)}
                        className="h-4 w-4 rounded border-[#CED5CC] accent-[#173B32]"
                      />
                      Use STARTTLS encryption (recommended for port 587)
                    </label>
                    {customSmtpPasswordSet && (
                      <label className="flex items-center gap-2 text-[#A24440]">
                        <input
                          type="checkbox"
                          checked={clearSavedPassword}
                          onChange={(e) => {
                            setClearSavedPassword(e.target.checked);
                            if (e.target.checked) setCustomSmtpPassword("");
                          }}
                          className="h-4 w-4 rounded border-[#E6B8B6] accent-[#C75A55]"
                        />
                        Clear saved password
                      </label>
                    )}
                  </div>

                  <div className="flex items-center gap-2 text-[11px] text-[#173B32]">
                    <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-[#27835D]" />
                    Passwords are encrypted with Fernet before storing in the
                    database and are never returned to the frontend or logged.
                  </div>
                </div>
              )}
            </div>
          )}

          {isAdmin ? (
            <div className="flex justify-end pt-2">
              <Button type="submit" loading={saving}>
                Save Changes
              </Button>
            </div>
          ) : (
            <p className="text-xs text-[#63716A]">
              Only workspace Owners and Admins can modify organization settings.
            </p>
          )}
        </Card>
      </form>

      {isAdmin && (
        <Card className="max-w-3xl space-y-3 p-6">
          <h2 className="text-sm font-semibold text-[#172923]">
            Verify Outbound Email (Send Test Email)
          </h2>
          <p className="text-xs text-[#63716A]">
            Save your changes above first, then send a quick test email to
            confirm your Sender Name, Reply-To, and SMTP settings work end-to-end.
          </p>
          <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
            <div className="flex-1">
              <Field label="Recipient email">
                <Input
                  type="email"
                  value={testToEmail}
                  onChange={(e) => setTestToEmail(e.target.value)}
                  placeholder="you@example.com"
                />
              </Field>
            </div>
            <Button
              type="button"
              variant="secondary"
              loading={testingEmail}
              disabled={!testToEmail.trim()}
              onClick={() => void handleSendTestEmail()}
            >
              <Send className="h-3.5 w-3.5" />
              Send Test Email
            </Button>
          </div>
          {testResult && (
            <Alert
              tone={testResult.ok ? "success" : "error"}
              message={
                testResult.ok
                  ? testResult.mode === "sandbox"
                    ? `Sandbox test passed (no external email sent). Display name: "${testResult.from_name}"${testResult.reply_to ? ` · Reply-To: ${testResult.reply_to}` : ""}.`
                    : `Test email sent via ${testResult.mode === "custom_smtp" ? "Custom SMTP" : "Platform SMTP"} from "${testResult.from_name}" <${testResult.from_email ?? "configured"}>${testResult.reply_to ? ` · Reply-To: ${testResult.reply_to}` : ""}.`
                  : testResult.error_summary ?? "Test email delivery failed."
              }
            />
          )}
        </Card>
      )}
    </div>
  );
}
