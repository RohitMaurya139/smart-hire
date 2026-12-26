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
        <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
          Team &amp; Access Control
        </h1>
        <p className="mt-0.5 text-sm text-[#63716A]">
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
          <div className="mb-4 flex items-center gap-2">
            <MailPlus className="h-4 w-4 text-[#173B32]" />
            <h2 className="text-sm font-semibold text-[#172923]">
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
        <div className="border-b border-[#E1E6DF] px-5 py-3">
          <h2 className="text-sm font-semibold text-[#172923]">
            Workspace Members ({members.length})
          </h2>
        </div>
        <div className="divide-y divide-[#E1E6DF]">
          {members.map((m) => {
            const isSelf = m.user_id === context?.user.id;
            return (
              <div
                key={m.id}
                className="flex flex-col gap-3 px-5 py-3.5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="text-sm font-medium text-[#172923]">
                      {m.full_name}
                    </p>
                    <Badge tone={m.is_active ? "green" : "neutral"}>
                      {m.is_active ? "Active" : "Inactive"}
                    </Badge>
                    {isSelf && <Badge tone="purple">You</Badge>}
                  </div>
                  <p className="text-xs text-[#63716A]">
                    {m.email} · Joined {formatDate(m.joined_at)}
                  </p>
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
          <div className="border-b border-[#E1E6DF] px-5 py-3">
            <h2 className="text-sm font-semibold text-[#172923]">
              Invitations ({invites.length})
            </h2>
          </div>
          <div className="divide-y divide-[#E1E6DF]">
            {invites.map((inv) => (
              <div
                key={inv.id}
                className="flex flex-col gap-2 px-5 py-3 text-sm sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <p className="font-medium text-[#172923]">{inv.email}</p>
                  <p className="text-xs text-[#63716A]">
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
                      className="text-[#C75A55] hover:bg-[#FAECEB]"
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
