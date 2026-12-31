"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  CheckCircle2,
  Copy,
  Mail,
  Send,
  Sparkles,
  Trash2,
} from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  PageLoader,
  Select,
  Textarea,
  statusBadgeTone,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { ApiError, apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type {
  ApplicationItem,
  CommunicationItem,
  CommunicationStatus,
  CommunicationType,
  EmailConfigStatus,
  PaginatedResponse,
} from "@/types/api";

const COMM_TYPES: CommunicationType[] = [
  "application_confirmation",
  "interview_invitation",
  "interview_reminder",
  "follow_up",
  "status_update",
];

function CommunicationsWorkspace() {
  const { context } = useAuth();
  const searchParams = useSearchParams();

  const [comms, setComms] = useState<CommunicationItem[]>([]);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [selected, setSelected] = useState<CommunicationItem | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [loading, setLoading] = useState(true);

  const [appId, setAppId] = useState(searchParams.get("application_id") ?? "");
  const [commType, setCommType] = useState<CommunicationType>(
    (searchParams.get("comm_type") as CommunicationType) || "interview_invitation"
  );
  const [interviewId] = useState(searchParams.get("interview_id") ?? "");
  const [tone, setTone] = useState<"professional" | "warm" | "formal">("professional");
  const [customNotes, setCustomNotes] = useState("");

  const [editSubject, setEditSubject] = useState("");
  const [editBody, setEditBody] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [emailConfig, setEmailConfig] = useState<EmailConfigStatus | null>(null);

  const isAdmin = context?.role === "owner" || context?.role === "admin";

  const selectComm = useCallback((item: CommunicationItem | null) => {
    setSelected(item);
    setEditSubject(item?.subject ?? "");
    setEditBody(item?.body_draft ?? "");
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const q = statusFilter ? `?comm_status=${statusFilter}` : "";
      const [commList, appRes, mailCfg] = await Promise.all([
        apiRequest<CommunicationItem[]>(`/communications${q}`),
        apiRequest<PaginatedResponse<ApplicationItem>>("/applications?page_size=100"),
        apiRequest<EmailConfigStatus>("/communications/email-config").catch(() => null),
      ]);
      setComms(commList);
      setApplications(appRes.items);
      if (mailCfg) setEmailConfig(mailCfg);
      if (selected) {
        const refreshed = commList.find((c) => c.id === selected.id) ?? null;
        selectComm(refreshed);
      } else if (commList.length > 0 && !appId) {
        selectComm(commList[0]);
      }
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load communications."
      );
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleDraft = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!appId) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const created = await apiRequest<CommunicationItem>("/communications/draft", {
        method: "POST",
        body: {
          application_id: appId,
          comm_type: commType,
          tone,
          custom_notes: customNotes,
          interview_id: interviewId || null,
        },
      });
      setComms((prev) => [created, ...prev]);
      selectComm(created);
      setCustomNotes("");
      setFeedback(
        "AI communication draft created. Review placeholders and edit before approving."
      );
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to draft communication."
      );
    } finally {
      setBusy(false);
    }
  };

  const handleSaveEdits = async () => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<CommunicationItem>(
        `/communications/${selected.id}`,
        {
          method: "PATCH",
          body: { subject: editSubject, body_draft: editBody },
        }
      );
      setComms((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      selectComm(updated);
      setFeedback("Edits saved. Draft status reset to require re-approval.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save edits.");
    } finally {
      setBusy(false);
    }
  };

  const handleApprove = async () => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const hasEdits =
        editSubject !== selected.subject || editBody !== selected.body_draft;
      if (hasEdits) {
        const saved = await apiRequest<CommunicationItem>(
          `/communications/${selected.id}`,
          {
            method: "PATCH",
            body: { subject: editSubject, body_draft: editBody },
          }
        );
        setComms((prev) => prev.map((c) => (c.id === saved.id ? saved : c)));
      }
      const updated = await apiRequest<CommunicationItem>(
        `/communications/${selected.id}/approve`,
        { method: "POST" }
      );
      setComms((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      selectComm(updated);
      const isLiveSmtp =
        emailConfig?.mode === "custom_smtp" ||
        emailConfig?.mode === "platform_smtp" ||
        (emailConfig?.email_backend === "smtp" && emailConfig.smtp_configured);
      setFeedback(
        hasEdits
          ? isLiveSmtp
            ? "Edits saved and draft approved. Ready to send via SMTP."
            : "Edits saved and draft approved. Ready to copy or send (sandbox)."
          : isLiveSmtp
          ? "Draft approved by human reviewer. Ready to send via SMTP."
          : "Draft approved by human reviewer. Ready to copy or send (sandbox)."
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Approval failed.");
    } finally {
      setBusy(false);
    }
  };

  const handleSendApproved = async () => {
    if (!selected) return;
    if (editSubject !== selected.subject || editBody !== selected.body_draft) {
      setError(
        "You have unsaved edits. Click 'Save & Approve' first so your updated email is sent."
      );
      return;
    }
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<CommunicationItem>(
        `/communications/${selected.id}/send`,
        { method: "POST" }
      );
      setComms((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      selectComm(updated);
      if (updated.status === "sent") {
        setFeedback(`Email dispatched via SMTP to ${updated.recipient_email}.`);
      } else if (updated.status === "sent_sandbox") {
        setFeedback(
          "Logged as sent in local sandbox mode (set EMAIL_BACKEND=smtp in .env for real delivery)."
        );
      } else {
        setError(updated.delivery_error ?? "SMTP delivery failed.");
      }
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to send email."
      );
    } finally {
      setBusy(false);
    }
  };

  const handleMarkSent = async (deliveryMode: "sent_sandbox" | "copied") => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      if (deliveryMode === "copied") {
        const text = `To: ${selected.recipient_email}\nSubject: ${editSubject}\n\n${editBody}`;
        await navigator.clipboard.writeText(text);
      }
      const updated = await apiRequest<CommunicationItem>(
        `/communications/${selected.id}/mark-sent`,
        {
          method: "POST",
          body: { delivery_mode: deliveryMode },
        }
      );
      setComms((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
      selectComm(updated);
      setFeedback(
        deliveryMode === "copied"
          ? "Approved message copied to clipboard and logged in audit trail."
          : "Logged as sent in local sandbox mode (no external email dispatched)."
      );
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Action failed — approve draft first."
      );
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async () => {
    if (!selected || !isAdmin) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/communications/${selected.id}`, { method: "DELETE" });
      const nextList = comms.filter((c) => c.id !== selected.id);
      setComms(nextList);
      selectComm(nextList[0] ?? null);
      setFeedback("Draft deleted and recorded in audit trail.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Delete failed.");
    } finally {
      setBusy(false);
    }
  };

  const isLocked =
    selected &&
    (selected.status === "sent_sandbox" ||
      selected.status === "sent" ||
      selected.status === "cancelled");
  const hasUnsavedEdits = Boolean(
    selected &&
      !isLocked &&
      (editSubject !== selected.subject || editBody !== selected.body_draft)
  );
  const canDeliver = Boolean(
    selected &&
      !hasUnsavedEdits &&
      (selected.status === "approved" ||
        selected.status === "copied" ||
        selected.status === "failed" ||
        selected.status === "sent_sandbox")
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            Candidate Communications
          </h1>
          <p className="mt-0.5 text-sm text-ink-600">
            Draft confirmations, interview invites, reminders, and updates.
            Human approval is mandatory before copying or sending.
          </p>
        </div>
        <Select
          aria-label="Filter communications by status"
          className="sm:w-52"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All statuses</option>
          {(
            ["draft", "approved", "copied", "sent_sandbox", "sent", "failed"] as CommunicationStatus[]
          ).map(
            (s) => (
              <option key={s} value={s}>
                {formatLabel(s)}
              </option>
            )
          )}
        </Select>
      </div>

      <Alert
        tone={emailConfig?.smtp_configured ? "success" : "info"}
        message={
          emailConfig?.mode === "custom_smtp"
            ? `Custom SMTP active: "${emailConfig.from_name ?? "Workspace"}" <${emailConfig.from_email ?? ""}>${emailConfig.reply_to ? ` · Reply-To: ${emailConfig.reply_to}` : ""}. Human approval is strictly required before every send.`
            : emailConfig?.smtp_configured
            ? `Platform SMTP active: "${emailConfig.from_name ?? "SmartHire"}" via <${emailConfig.from_email ?? ""}>${emailConfig.reply_to ? ` · Replies go to ${emailConfig.reply_to}` : ""}. Configure Custom SMTP in Settings to send from your own address.`
            : "Local sandbox mode (₹0): SmartHire never auto-sends external emails. Add your own SMTP credentials in Settings (or platform .env) to enable real delivery after approval."
        }
      />

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-ink-900">
          <Sparkles className="h-4 w-4 text-[#B79A62]" />
          Generate Editable Communication Draft
        </h2>
        <form onSubmit={(e) => void handleDraft(e)} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Field label="Application" required>
              <Select
                required
                value={appId}
                onChange={(e) => setAppId(e.target.value)}
              >
                <option value="">Select candidate &amp; role...</option>
                {applications.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.candidate_name} — {a.job_title}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Message type">
              <Select
                value={commType}
                onChange={(e) => setCommType(e.target.value as CommunicationType)}
              >
                {COMM_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {formatLabel(t)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Tone">
              <Select
                value={tone}
                onChange={(e) =>
                  setTone(e.target.value as "professional" | "warm" | "formal")
                }
              >
                <option value="professional">Professional</option>
                <option value="warm">Warm</option>
                <option value="formal">Formal</option>
              </Select>
            </Field>
            <Field label="Optional recruiter context">
              <Input
                placeholder="e.g. panel name or prep note"
                value={customNotes}
                onChange={(e) => setCustomNotes(e.target.value)}
              />
            </Field>
          </div>
          <div className="flex justify-end">
            <Button type="submit" loading={busy} disabled={!appId}>
              <Sparkles className="h-4 w-4" /> Draft with SmartHire
            </Button>
          </div>
        </form>
      </Card>

      {loading ? (
        <PageLoader label="Loading communication drafts..." />
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="space-y-2.5 lg:col-span-4">
            {comms.length === 0 ? (
              <EmptyState
                icon={<Mail className="h-5 w-5" />}
                title="No communication drafts"
                description="Generate an editable confirmation, interview invite, reminder, or status update above."
              />
            ) : (
              comms.map((item) => (
                <Card
                  key={item.id}
                  onClick={() => selectComm(item)}
                  className={`cursor-pointer p-4 transition-colors hover:border-focus-ring ${
                    selected?.id === item.id
                      ? "border-forest dark:border-sage ring-1 ring-forest/30"
                      : ""
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-ink-900">
                        {item.candidate_name}
                      </p>
                      <p className="truncate text-xs text-ink-600">
                        {formatLabel(item.comm_type)} · {item.job_title}
                      </p>
                      <p className="mt-1 text-[11px] text-ink-500">
                        {formatDate(item.created_at)}
                      </p>
                    </div>
                    <Badge tone={statusBadgeTone(item.status)}>
                      {formatLabel(item.status)}
                    </Badge>
                  </div>
                </Card>
              ))
            )}
          </div>

          <div className="lg:col-span-8">
            {!selected ? (
              <EmptyState
                icon={<Mail className="h-5 w-5" />}
                title="Select a draft"
                description="Choose a communication draft to verify placeholders, edit text, approve, and copy."
              />
            ) : (
              <Card className="space-y-4 p-6">
                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-border pb-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="text-base font-semibold text-ink-900">
                        {selected.candidate_name}
                      </h2>
                      <Badge tone={statusBadgeTone(selected.status)}>
                        {formatLabel(selected.status)}
                      </Badge>
                      <Badge tone="neutral">
                        {formatLabel(selected.source_origin)}
                      </Badge>
                    </div>
                    <p className="mt-0.5 text-xs text-ink-600">
                      To: {selected.recipient_email} · {selected.job_title}
                    </p>
                  </div>
                  {isAdmin && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => void handleDelete()}
                      disabled={busy}
                      className="text-semantic-error hover:bg-semantic-error/10"
                    >
                      <Trash2 className="h-3.5 w-3.5" /> Delete
                    </Button>
                  )}
                </div>

                {selected.delivery_error && (
                  <Alert tone="error" message={`Delivery error: ${selected.delivery_error}`} />
                )}

                {selected.placeholders_to_verify.length > 0 && (
                  <div className="rounded-input border border-[#ECD9B4] bg-[#FBF4E7] p-3.5 text-xs text-[#9A6A22] dark:border-[#A96D20]/40 dark:bg-[#A96D20]/15 dark:text-[#F4CA81]">
                    <p className="flex items-center gap-1.5 font-semibold">
                      <AlertTriangle className="h-3.5 w-3.5" />
                      Verify before approving:
                    </p>
                    <p className="mt-1">
                      {selected.placeholders_to_verify.join(" · ")}
                    </p>
                  </div>
                )}

                <Field label="Subject">
                  <Input
                    value={editSubject}
                    disabled={Boolean(isLocked)}
                    onChange={(e) => setEditSubject(e.target.value)}
                  />
                </Field>
                <Field label="Email body draft">
                  <Textarea
                    rows={11}
                    value={editBody}
                    disabled={Boolean(isLocked)}
                    onChange={(e) => setEditBody(e.target.value)}
                  />
                </Field>

                {hasUnsavedEdits && (
                  <Alert
                    tone="info"
                    message="Unsaved edits detected — click Save & Approve to lock in your changes before sending."
                  />
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 border-t border-border pt-4">
                  <div className="flex flex-wrap gap-2">
                    {!isLocked && (
                      <Button
                        variant="secondary"
                        size="sm"
                        loading={busy}
                        disabled={!hasUnsavedEdits}
                        onClick={() => void handleSaveEdits()}
                      >
                        Save Edits
                      </Button>
                    )}
                    {!isLocked && (selected.status === "draft" || hasUnsavedEdits) && (
                      <Button
                        size="sm"
                        loading={busy}
                        onClick={() => void handleApprove()}
                      >
                        <CheckCircle2 className="h-3.5 w-3.5" />{" "}
                        {hasUnsavedEdits ? "Save & Approve" : "Approve Draft"}
                      </Button>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      variant="secondary"
                      size="sm"
                      disabled={!canDeliver || busy}
                      onClick={() => void handleMarkSent("copied")}
                    >
                      <Copy className="h-3.5 w-3.5" /> Copy Approved
                    </Button>
                    <Button
                      size="sm"
                      loading={busy}
                      disabled={!canDeliver || busy || selected.status === "sent"}
                      onClick={() => void handleSendApproved()}
                    >
                      <Send className="h-3.5 w-3.5" />
                      {emailConfig?.smtp_configured
                        ? emailConfig.mode === "custom_smtp"
                          ? "Send (Custom SMTP)"
                          : "Send Email (SMTP)"
                        : "Send (Sandbox)"}
                    </Button>
                  </div>
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default function CommunicationsPage() {
  return (
    <Suspense fallback={<PageLoader label="Loading communications..." />}>
      <CommunicationsWorkspace />
    </Suspense>
  );
}
