"use client";

import React, { useEffect, useState } from "react";

import {
  Alert,
  Button,
  Card,
  Field,
  Input,
  PageLoader,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { ApiError, apiRequest } from "@/lib/api";
import type { OrganizationSummary } from "@/types/api";

export default function SettingsPage() {
  const { context, refresh } = useAuth();
  const isAdmin = context?.role === "owner" || context?.role === "admin";

  const [name, setName] = useState("");
  const [industry, setIndustry] = useState("");
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [currency, setCurrency] = useState("INR");
  const [retentionDays, setRetentionDays] = useState("365");
  const [autopilotEnabled, setAutopilotEnabled] = useState(true);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  useEffect(() => {
    apiRequest<OrganizationSummary>("/organizations/current")
      .then((org) => {
        setName(org.name);
        setIndustry(org.industry ?? "");
        setTimezone(org.default_timezone);
        setCurrency(org.default_currency);
        setRetentionDays(String(org.retention_days));
        setAutopilotEnabled(org.autopilot_enabled ?? true);
      })
      .catch((err: unknown) =>
        setError(
          err instanceof Error ? err.message : "Failed to load settings."
        )
      )
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      await apiRequest("/organizations/current", {
        method: "PATCH",
        body: {
          name,
          industry: industry || null,
          default_timezone: timezone,
          default_currency: currency.toUpperCase(),
          retention_days: Number(retentionDays),
          autopilot_enabled: autopilotEnabled,
        },
      });
      await refresh();
      setFeedback("Organization settings saved.");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to save settings."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <PageLoader label="Loading settings..." />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">
          Settings
        </h1>
        <p className="mt-0.5 text-sm text-ink-500">
          Configure workspace defaults, localization, and candidate data
          retention.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      <Card className="max-w-2xl p-6">
        <form onSubmit={(e) => void handleSave(e)} className="space-y-4">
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
          {isAdmin ? (
            <div className="flex justify-end pt-2">
              <Button type="submit" loading={saving}>
                Save Changes
              </Button>
            </div>
          ) : (
            <p className="text-xs text-ink-500">
              Only workspace Owners and Admins can modify organization settings.
            </p>
          )}
        </form>
      </Card>
    </div>
  );
}
