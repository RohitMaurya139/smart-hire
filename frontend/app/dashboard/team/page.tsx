"use client";

import React, { useCallback, useEffect, useState } from "react";
import { MailPlus, UserCheck, UserX, XCircle } from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  Field,
  Input,
  PageLoader,
  Select,
  statusBadgeTone,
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
        `Invitation created for ${created.email}. Invitees can accept tokens during /onboarding.`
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
      setFeedback("Member role updated (audit logged).");
      await loadTeam();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to update member role."
      );
    }
  };

  const handleToggleActive = async (member: MemberItem) => {
    setError(null);
    setFeedback(null);
    if (
      member.is_active &&
      !window.confirm(`Deactivate ${member.full_name}'s workspace access?`)
    ) {
      return;
    }
    try {
      if (member.is_active) {
        await apiRequest(`/members/${member.id}`, { method: "DELETE" });
        setFeedback(`${member.full_name} deactivated (audit logged).`);
      } else {
        await apiRequest(`/members/${member.id}/reactivate`, {
          method: "POST",
        });
        setFeedback(`${member.full_name} reactivated (audit logged).`);
      }
      await loadTeam();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to update member status."
      );
    }
  };

  const handleRevoke = async (inv: InvitationItem) => {
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/members/invitations/${inv.id}/revoke`, {
        method: "POST",
      });
      setFeedback(`Invitation for ${inv.email} revoked.`);
      await loadTeam();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to revoke invitation."
      );
    }
  };

  if (loading) return <PageLoader label="Loading team members..." />;

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
          Access &amp; Roles
        </p>
        <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
          Team &amp; Access Control
        </h1>
        <p className="mt-1 text-sm text-ink-600">
          Manage workspace members, RBAC permissions, deactivation, and pending
          invitations.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}
      {latestToken && (
        <Alert
          tone="info"
          message={`Local dev invite token (shown once — hashed in DB): ${latestToken}`}
        />
      )}

      {isAdmin && (
        <Card className="p-6">
          <div className="mb-4 flex items-center gap-2.5">
            <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
              <MailPlus className="h-4 w-4" />
            </span>
            <h2 className="text-base font-semibold text-ink-900">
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
                  placeholder="colleague@example.com"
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
        <div className="border-b border-border px-6 py-4">
          <h2 className="text-base font-semibold text-ink-900">
            Workspace Members ({members.length})
          </h2>
        </div>
        <div className="divide-y divide-border/70">
          {members.map((m) => {
            const isSelf = m.user_id === context?.user.id;
            return (
              <div
                key={m.id}
                className="flex flex-col gap-3 px-6 py-4 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="flex items-center gap-3">
                  <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-forest text-xs font-bold text-ivory dark:bg-brand-600 dark:text-evergreen">
                    {m.full_name
                      .split(" ")
                      .slice(0, 2)
                      .map((p) => p[0]?.toUpperCase() ?? "")
                      .join("") || "M"}
                  </span>
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="text-sm font-semibold text-ink-900">
                        {m.full_name}
                      </p>
                      <Badge tone={m.is_active ? "green" : "neutral"}>
                        {m.is_active ? "Active" : "Inactive"}
                      </Badge>
                      {isSelf && <Badge tone="purple">You</Badge>}
                    </div>
                    <p className="text-xs text-ink-500">
                      {m.email} · Joined {formatDate(m.joined_at)}
                    </p>
                  </div>
                </div>
                {isAdmin ? (
                  <div className="flex flex-wrap items-center gap-2">
                    <Select
                      aria-label={`Change role for ${m.full_name}`}
                      className="w-36"
                      value={m.role}
                      disabled={!m.is_active}
                      onChange={(e) =>
                        void handleRoleChange(m.id, e.target.value as OrgRole)
                      }
                    >
                      <option value="owner">Owner</option>
                      <option value="admin">Admin</option>
                      <option value="recruiter">Recruiter</option>
                      <option value="interviewer">Interviewer</option>
                    </Select>
                    {!isSelf && (
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => void handleToggleActive(m)}
                      >
                        {m.is_active ? (
                          <>
                            <UserX className="h-3.5 w-3.5" /> Deactivate
                          </>
                        ) : (
                          <>
                            <UserCheck className="h-3.5 w-3.5" /> Reactivate
                          </>
                        )}
                      </Button>
                    )}
                  </div>
                ) : (
                  <Badge tone="blue">{formatLabel(m.role)}</Badge>
                )}
              </div>
            );
          })}
        </div>
      </Card>

      {isAdmin && invites.length > 0 && (
        <Card className="overflow-hidden">
          <div className="border-b border-border px-6 py-4">
            <h2 className="text-base font-semibold text-ink-900">
              Invitations ({invites.length})
            </h2>
          </div>
          <div className="divide-y divide-border/70">
            {invites.map((inv) => (
              <div
                key={inv.id}
                className="flex flex-col gap-2 px-6 py-4 text-sm sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <p className="font-semibold text-ink-900">{inv.email}</p>
                  <p className="text-xs text-ink-500">
                    Expires {formatDate(inv.expires_at)}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Badge tone="neutral">{formatLabel(inv.role)}</Badge>
                  <Badge tone={statusBadgeTone(inv.status)}>
                    {formatLabel(inv.status)}
                  </Badge>
                  {inv.status === "pending" && (
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-semantic-error hover:bg-semantic-error/10"
                      onClick={() => void handleRevoke(inv)}
                    >
                      <XCircle className="h-3.5 w-3.5" /> Revoke
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
}
