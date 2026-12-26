"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CheckSquare, Plus, UserCheck } from "lucide-react";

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
import { ApiError, apiRequest } from "@/lib/api";
import { formatLabel } from "@/lib/utils";
import type {
  ApplicationItem,
  OnboardingChecklistItem,
  OnboardingRecordItem,
  OnboardingStatus,
  PaginatedResponse,
} from "@/types/api";

export default function OnboardingPage() {
  const [records, setRecords] = useState<OnboardingRecordItem[]>([]);
  const [selectedApps, setSelectedApps] = useState<ApplicationItem[]>([]);
  const [active, setActive] = useState<OnboardingRecordItem | null>(null);
  const [loading, setLoading] = useState(true);

  const [newAppId, setNewAppId] = useState("");
  const [joiningDate, setJoiningDate] = useState("");
  const [editJoining, setEditJoining] = useState("");
  const [editStatus, setEditStatus] = useState<OnboardingStatus>("pending");
  const [editOffer, setEditOffer] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const selectRecord = useCallback((rec: OnboardingRecordItem | null) => {
    setActive(rec);
    setEditJoining(rec?.joining_date ?? "");
    setEditStatus(rec?.status ?? "pending");
    setEditOffer(rec?.offer_draft ?? "");
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [recs, appsRes] = await Promise.all([
        apiRequest<OnboardingRecordItem[]>("/onboarding-records"),
        apiRequest<PaginatedResponse<ApplicationItem>>(
          "/applications?stage=selected&page_size=100"
        ),
      ]);
      setRecords(recs);
      setSelectedApps(appsRes.items);
      if (recs.length > 0 && !active) {
        selectRecord(recs[0]);
      }
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load onboarding."
      );
    } finally {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const existingAppIds = new Set(records.map((r) => r.application_id));
  const availableApps = selectedApps.filter((a) => !existingAppIds.has(a.id));

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newAppId) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const created = await apiRequest<OnboardingRecordItem>(
        "/onboarding-records",
        {
          method: "POST",
          body: {
            application_id: newAppId,
            joining_date: joiningDate || null,
          },
        }
      );
      setRecords((prev) => [created, ...prev]);
      selectRecord(created);
      setNewAppId("");
      setJoiningDate("");
      setFeedback("Onboarding checklist initialized for selected candidate.");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to create onboarding."
      );
    } finally {
      setBusy(false);
    }
  };

  const handleToggleChecklist = async (item: OnboardingChecklistItem) => {
    if (!active) return;
    const nextList = active.checklist.map((c) =>
      c.id === item.id ? { ...c, completed: !c.completed } : c
    );
    try {
      const updated = await apiRequest<OnboardingRecordItem>(
        `/onboarding-records/${active.id}`,
        { method: "PATCH", body: { checklist: nextList } }
      );
      setRecords((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
      selectRecord(updated);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Checklist update failed."
      );
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!active) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<OnboardingRecordItem>(
        `/onboarding-records/${active.id}`,
        {
          method: "PATCH",
          body: {
            joining_date: editJoining || null,
            status: editStatus,
            offer_draft: editOffer,
          },
        }
      );
      setRecords((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
      selectRecord(updated);
      setFeedback("Onboarding record saved (audit logged).");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Save failed.");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <PageLoader label="Loading onboarding records..." />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
          Candidate Onboarding
        </h1>
        <p className="mt-0.5 text-sm text-[#63716A]">
          Transition human-selected candidates into structured joining
          checklists and editable offer drafts.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-[#172923]">
          <Plus className="h-4 w-4 text-[#173B32]" />
          Start Onboarding from Selected Application
        </h2>
        {availableApps.length === 0 ? (
          <p className="text-xs text-[#63716A]">
            Move a candidate to the <strong>Selected</strong> stage in the
            Applications pipeline to start onboarding.
          </p>
        ) : (
          <form
            onSubmit={(e) => void handleCreate(e)}
            className="grid gap-4 sm:grid-cols-3 sm:items-end"
          >
            <Field label="Selected application" required>
              <Select
                required
                value={newAppId}
                onChange={(e) => setNewAppId(e.target.value)}
              >
                <option value="">Select candidate...</option>
                {availableApps.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.candidate_name} — {a.job_title}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Tentative joining date">
              <Input
                type="date"
                value={joiningDate}
                onChange={(e) => setJoiningDate(e.target.value)}
              />
            </Field>
            <Button type="submit" loading={busy}>
              <UserCheck className="h-4 w-4" /> Start Onboarding
            </Button>
          </form>
        )}
      </Card>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-2.5 lg:col-span-4">
          {records.length === 0 ? (
            <EmptyState
              icon={<UserCheck className="h-5 w-5" />}
              title="No onboarding records"
              description="Selected hires will appear here with joining dates, checklists, and internal offer drafts."
            />
          ) : (
            records.map((rec) => {
              const done = rec.checklist.filter((c) => c.completed).length;
              return (
                <Card
                  key={rec.id}
                  onClick={() => selectRecord(rec)}
                  className={`cursor-pointer p-4 transition-colors hover:border-[#6D9C82] ${
                    active?.id === rec.id
                      ? "border-[#173B32] ring-1 ring-[#173B32]/20"
                      : ""
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-[#172923]">
                        {rec.candidate_name}
                      </p>
                      <p className="truncate text-xs text-[#63716A]">
                        {rec.job_title}
                      </p>
                      <p className="mt-1 text-[11px] text-[#89948D]">
                        Checklist: {done}/{rec.checklist.length} · Joining:{" "}
                        {rec.joining_date ?? "TBD"}
                      </p>
                    </div>
                    <Badge tone={statusBadgeTone(rec.status)}>
                      {formatLabel(rec.status)}
                    </Badge>
                  </div>
                </Card>
              );
            })
          )}
        </div>

        <div className="lg:col-span-8">
          {!active ? (
            <EmptyState
              icon={<CheckSquare className="h-5 w-5" />}
              title="Select an onboarding record"
              description="Review the joining checklist and offer summary draft for a selected hire."
            />
          ) : (
            <Card className="space-y-5 p-6">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E1E6DF] pb-4">
                <div>
                  <h2 className="text-base font-semibold text-[#172923]">
                    {active.candidate_name} — {active.job_title}
                  </h2>
                  <p className="text-xs text-[#63716A]">
                    Internal onboarding workflow (human-managed; no auto-sent
                    offers).
                  </p>
                </div>
                <Badge tone={statusBadgeTone(active.status)}>
                  {formatLabel(active.status)}
                </Badge>
              </div>

              <div className="space-y-2">
                <h3 className="text-xs font-semibold uppercase tracking-wide text-[#63716A]">
                  Joining Checklist
                </h3>
                {active.checklist.map((item) => (
                  <label
                    key={item.id}
                    className="flex cursor-pointer items-center gap-2.5 rounded-lg border border-[#E1E6DF] bg-[#F5F1E8]/55 px-3 py-2.5 text-sm text-[#172923]"
                  >
                    <input
                      type="checkbox"
                      checked={item.completed}
                      onChange={() => void handleToggleChecklist(item)}
                      className="h-4 w-4 rounded border-[#CED5CC] accent-[#173B32]"
                    />
                    <span className={item.completed ? "line-through text-[#63716A]" : ""}>
                      {item.label}
                    </span>
                  </label>
                ))}
              </div>

              <form onSubmit={(e) => void handleSave(e)} className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <Field label="Joining date">
                    <Input
                      type="date"
                      value={editJoining}
                      onChange={(e) => setEditJoining(e.target.value)}
                    />
                  </Field>
                  <Field label="Onboarding status">
                    <Select
                      value={editStatus}
                      onChange={(e) =>
                        setEditStatus(e.target.value as OnboardingStatus)
                      }
                    >
                      <option value="pending">Pending</option>
                      <option value="in_progress">In Progress</option>
                      <option value="completed">Completed</option>
                      <option value="deferred">Deferred</option>
                    </Select>
                  </Field>
                </div>
                <Field label="Offer summary draft (internal)">
                  <Textarea
                    rows={6}
                    value={editOffer}
                    onChange={(e) => setEditOffer(e.target.value)}
                  />
                </Field>
                <div className="flex justify-end">
                  <Button type="submit" loading={busy}>
                    Save Onboarding Record
                  </Button>
                </div>
              </form>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
