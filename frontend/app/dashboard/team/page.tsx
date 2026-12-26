"use client";

import React, { useCallback, useEffect, useState } from "react";
import { MailPlus } from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  Field,
  Input,
  PageLoader,
  Select,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { ApiError, apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type { InvitationItem, MemberItem, OrgRole } from "@/types/api";

export default function TeamPage() {
  const { context } = useAuth();
  const isAdmin = context?.role === "owner" || context?.role === "admin";

  const [members, setMembers] = useState<MemberItem[]>([]);
  const [invites, setInvites] = useState<InvitationItem[]>([]);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState<OrgRole>("recruiter");
  const [latestToken, setLatestToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [sending, setSending] = useState(false);

  const loadTeam = useCallback(async () => {
    setLoading(true);
    try {
      const membersRes = await apiRequest<MemberItem[]>("/members");
      setMembers(membersRes);
      if (isAdmin) {
        const invitesRes = await apiRequest<InvitationItem[]>(
          "/members/invitations"
        );
        setInvites(invitesRes);
      }
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load team data."
      );
    } finally {
      setLoading(false);
    }
  }, [isAdmin]);

  useEffect(() => {
    void loadTeam();
  }, [loadTeam]);

  const handleInvite = async (e: React.FormEvent) => {
    e.preventDefault();
    setSending(true);
    setError(null);
    setFeedback(null);
    setLatestToken(null);
    try {
      const created = await apiRequest<InvitationItem>("/members/invitations", {
        method: "POST",
        body: { email: inviteEmail, role: inviteRole },
      });
      setInviteEmail("");
      setLatestToken(created.dev_invite_token ?? null);
      setFeedback(
        `Invitation created for ${created.email} (email delivery simulated locally).`
      );
      await loadTeam();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to create invitation."
      );
    } finally {
      setSending(false);
    }
  };

  const handleRoleChange = async (memberId: string, role: OrgRole) => {
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/members/${memberId}/role`, {
        method: "PATCH",
        body: { role },
      });
      setFeedback("Member role updated.");
      await loadTeam();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to update member role."
      );
    }
  };

  if (loading) return <PageLoader label="Loading team members..." />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">Team</h1>
        <p className="mt-0.5 text-sm text-ink-500">
          Manage workspace members and role-based access control (RBAC).
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}
      {latestToken && (
        <Alert
          tone="info"
          message={`Local dev invite token (shown once — never stored in plaintext): ${latestToken}`}
        />
      )}

      {isAdmin && (
        <Card className="p-6">
          <div className="mb-4 flex items-center gap-2">
            <MailPlus className="h-4 w-4 text-brand-600" />
            <h2 className="text-sm font-semibold text-ink-900">
              Invite Team Member
            </h2>
          </div>
          <form
            onSubmit={(e) => void handleInvite(e)}
            className="flex flex-col gap-3 sm:flex-row sm:items-end"
          >
            <div className="flex-1">
              <Field label="Email address" required>
                <Input
                  type="email"
                  required
                  placeholder="colleague@company.com"
                  value={inviteEmail}
                  onChange={(e) => setInviteEmail(e.target.value)}
                />
              </Field>
            </div>
            <div className="sm:w-44">
              <Field label="Role">
                <Select
                  value={inviteRole}
                  onChange={(e) => setInviteRole(e.target.value as OrgRole)}
                >
                  <option value="recruiter">Recruiter</option>
                  <option value="interviewer">Interviewer</option>
                  <option value="admin">Admin</option>
                </Select>
              </Field>
            </div>
            <Button type="submit" loading={sending}>
              Send Invite
            </Button>
          </form>
        </Card>
      )}

      <Card className="overflow-hidden">
        <div className="border-b border-ink-200 px-5 py-3">
          <h2 className="text-sm font-semibold text-ink-900">
            Active Members ({members.length})
          </h2>
        </div>
        <div className="divide-y divide-ink-100">
          {members.map((m) => (
            <div
              key={m.id}
              className="flex flex-col gap-3 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between"
            >
              <div>
                <p className="text-sm font-medium text-ink-900">
                  {m.full_name}
                </p>
                <p className="text-xs text-ink-500">
                  {m.email} · Joined {formatDate(m.joined_at)}
                </p>
              </div>
              {isAdmin ? (
                <Select
                  aria-label={`Change role for ${m.full_name}`}
                  className="w-36"
                  value={m.role}
                  onChange={(e) =>
                    void handleRoleChange(m.id, e.target.value as OrgRole)
                  }
                >
                  <option value="owner">Owner</option>
                  <option value="admin">Admin</option>
                  <option value="recruiter">Recruiter</option>
                  <option value="interviewer">Interviewer</option>
                </Select>
              ) : (
                <Badge tone="blue">{formatLabel(m.role)}</Badge>
              )}
            </div>
          ))}
        </div>
      </Card>

      {isAdmin && invites.length > 0 && (
        <Card className="overflow-hidden">
          <div className="border-b border-ink-200 px-5 py-3">
            <h2 className="text-sm font-semibold text-ink-900">
              Pending Invitations ({invites.length})
            </h2>
          </div>
          <div className="divide-y divide-ink-100">
            {invites.map((inv) => (
              <div
                key={inv.id}
                className="flex items-center justify-between px-5 py-3 text-sm"
              >
                <div>
                  <p className="font-medium text-ink-900">{inv.email}</p>
                  <p className="text-xs text-ink-500">
                    Expires {formatDate(inv.expires_at)}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="neutral">{formatLabel(inv.role)}</Badge>
                  <Badge tone="amber">{formatLabel(inv.status)}</Badge>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
