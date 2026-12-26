"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Building2, MailCheck } from "lucide-react";

import { BrandLogo } from "@/components/ui/brand-logo";
import {
  Alert,
  Button,
  Card,
  Field,
  Input,
  PageLoader,
  Select,
} from "@/components/ui/primitives";
import {
  ApiError,
  apiRequest,
  clearStoredToken,
  getStoredToken,
  setStoredToken,
} from "@/lib/api";
import type { AuthTokenResponse, UserSummary } from "@/types/api";

export default function OnboardingPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [mode, setMode] = useState<"create" | "invite">("create");

  const [orgName, setOrgName] = useState("");
  const [industry, setIndustry] = useState("");
  const [sizeBand, setSizeBand] = useState("1-10");
  const [inviteToken, setInviteToken] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!getStoredToken()) {
      router.replace("/login");
      return;
    }
    apiRequest<UserSummary>("/auth/onboarding/me")
      .then((profile) => setUser(profile))
      .catch(() => {
        clearStoredToken();
        router.replace("/login");
      })
      .finally(() => setLoading(false));
  }, [router]);

  const handleCreateOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const res = await apiRequest<AuthTokenResponse>(
        "/auth/onboarding/organization",
        {
          method: "POST",
          body: {
            organization_name: orgName,
            industry: industry || null,
            size_band: sizeBand,
          },
        }
      );
      setStoredToken(res.access_token);
      router.replace("/dashboard");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Unable to create organization workspace."
      );
    } finally {
      setSubmitting(false);
    }
  };

  const handleAcceptInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const res = await apiRequest<AuthTokenResponse>(
        "/auth/onboarding/accept-invite",
        {
          method: "POST",
          body: { invite_token: inviteToken.trim() },
        }
      );
      setStoredToken(res.access_token);
      router.replace("/dashboard");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to accept invitation."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F5F1E8]">
        <PageLoader label="Preparing onboarding..." />
      </div>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#F5F1E8] px-4 py-12">
      <div className="w-full max-w-lg space-y-6">
        <div className="text-center">
          <div className="inline-flex">
            <BrandLogo variant="lockup" size="lg" />
          </div>
          <h1 className="mt-5 text-2xl font-semibold tracking-tight text-ink-900">
            Welcome, {user.full_name.split(" ")[0]}
          </h1>
          <p className="mt-1 text-sm text-ink-500">
            Signed in as <span className="font-medium text-ink-700">{user.email}</span>.
            Create your organization workspace or join an existing team.
          </p>
        </div>

        <div className="grid grid-cols-2 gap-2 rounded-xl border border-ink-200 bg-white p-1">
          <button
            type="button"
            onClick={() => {
              setMode("create");
              setError(null);
            }}
            className={`inline-flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-xs font-medium transition-colors ${
              mode === "create"
                ? "bg-ink-900 text-white"
                : "text-ink-600 hover:bg-ink-100"
            }`}
          >
            <Building2 className="h-3.5 w-3.5" />
            Create Organization
          </button>
          <button
            type="button"
            onClick={() => {
              setMode("invite");
              setError(null);
            }}
            className={`inline-flex items-center justify-center gap-2 rounded-lg px-3 py-2 text-xs font-medium transition-colors ${
              mode === "invite"
                ? "bg-ink-900 text-white"
                : "text-ink-600 hover:bg-ink-100"
            }`}
          >
            <MailCheck className="h-3.5 w-3.5" />
            Accept Invitation
          </button>
        </div>

        <Card className="p-6">
          {error && (
            <div className="mb-4">
              <Alert tone="error" message={error} />
            </div>
          )}

          {mode === "create" ? (
            <form
              onSubmit={(e) => void handleCreateOrg(e)}
              className="space-y-4"
            >
              <Field label="Organization / agency name" required>
                <Input
                  required
                  placeholder="Kaveri Tech Solutions"
                  value={orgName}
                  onChange={(e) => setOrgName(e.target.value)}
                />
              </Field>
              <div className="grid gap-4 sm:grid-cols-2">
                <Field label="Industry (optional)">
                  <Input
                    placeholder="Software, Staffing..."
                    value={industry}
                    onChange={(e) => setIndustry(e.target.value)}
                  />
                </Field>
                <Field label="Team size">
                  <Select
                    value={sizeBand}
                    onChange={(e) => setSizeBand(e.target.value)}
                  >
                    <option value="1-10">1–10 people</option>
                    <option value="11-50">11–50 people</option>
                    <option value="51-200">51–200 people</option>
                    <option value="200+">200+ people</option>
                  </Select>
                </Field>
              </div>
              <Button type="submit" className="w-full" loading={submitting}>
                Create Workspace &amp; Enter Dashboard
              </Button>
            </form>
          ) : (
            <form
              onSubmit={(e) => void handleAcceptInvite(e)}
              className="space-y-4"
            >
              <Field
                label="Invitation token"
                required
                hint="Paste the invite token shared by your organization admin (must match your verified email)."
              >
                <Input
                  required
                  placeholder="Paste token..."
                  value={inviteToken}
                  onChange={(e) => setInviteToken(e.target.value)}
                />
              </Field>
              <Button type="submit" className="w-full" loading={submitting}>
                Join Workspace
              </Button>
            </form>
          )}
        </Card>
      </div>
    </div>
  );
}
