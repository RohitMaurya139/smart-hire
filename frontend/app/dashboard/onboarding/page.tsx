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
import { cn, formatLabel } from "@/lib/utils";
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
        <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
          Post-Selection
        </p>
        <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
          Candidate Onboarding
        </h1>
        <p className="mt-1 text-sm text-ink-600">
          Transition human-selected candidates into structured joining
          checklists and editable offer drafts.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      <Card className="p-6">
        <h2 className="mb-4 flex items-center gap-2.5 text-base font-semibold text-ink-900">
          <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
            <Plus className="h-4 w-4" />
          </span>
          Start Onboarding from Selected Application
        </h2>
        {availableApps.length === 0 ? (
          <p className="text-xs text-ink-600">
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
        <div className="space-y-3 lg:col-span-4">
          {records.length === 0 ? (
            <EmptyState
              icon={<UserCheck className="h-5 w-5" />}
              title="No onboarding records"
              description="Selected hires will appear here with joining dates, checklists, and internal offer drafts."
            />
          ) : (
            records.map((rec) => {
              const done = rec.checklist.filter((c) => c.completed).length;
              const isSelected = active?.id === rec.id;
              return (
                <button
                  key={rec.id}
                  type="button"
                  onClick={() => selectRecord(rec)}
                  className={cn(
                    "w-full rounded-card p-4 text-left transition-all duration-150",
                    isSelected
                      ? "nm-inset ring-1 ring-forest/35"
                      : "nm-raised-sm hover:bg-hover-surface"
                  )}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-ink-900">
                        {rec.candidate_name}
                      </p>
                      <p className="truncate text-xs text-ink-500">
                        {rec.job_title}
                      </p>
                      <p className="mt-1.5 text-[11px] font-medium text-ink-500">
                        Checklist: {done}/{rec.checklist.length} · Joining:{" "}
                        {rec.joining_date ?? "TBD"}
                      </p>
                    </div>
                    <Badge tone={statusBadgeTone(rec.status)}>
                      {formatLabel(rec.status)}
                    </Badge>
                  </div>
                </button>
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
            <Card variant="elevated" className="space-y-5 p-6">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border pb-4">
                <div>
                  <h2 className="text-base font-semibold text-ink-900">
                    {active.candidate_name} — {active.job_title}
                  </h2>
                  <p className="text-xs text-ink-500">
                    Internal onboarding workflow (human-managed; no auto-sent
                    offers).
                  </p>
                </div>
                <Badge tone={statusBadgeTone(active.status)}>
                  {formatLabel(active.status)}
                </Badge>
              </div>

              <div className="space-y-2.5">
                <h3 className="text-xs font-bold uppercase tracking-wider text-ink-500">
                  Joining Checklist
                </h3>
                {active.checklist.map((item) => (
                  <label
                    key={item.id}
                    className="nm-inset flex cursor-pointer items-center gap-3 rounded-input px-4 py-3 text-sm text-ink-900"
                  >
                    <input
                      type="checkbox"
                      checked={item.completed}
                      onChange={() => void handleToggleChecklist(item)}
                      className="h-4 w-4 rounded border-border accent-forest"
                    />
                    <span
                      className={
                        item.completed ? "text-ink-500 line-through" : ""
                      }
                    >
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
