"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { GripVertical, KanbanSquare, Mail, X } from "lucide-react";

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
  statusBadgeTone,
} from "@/components/ui/primitives";
import { ApiError, apiRequest } from "@/lib/api";
import { formatLabel } from "@/lib/utils";
import type {
  ApplicationItem,
  ApplicationStage,
  JobItem,
  PaginatedResponse,
} from "@/types/api";

const STAGES: ApplicationStage[] = [
  "applied",
  "screening",
  "shortlisted",
  "interview",
  "selected",
  "rejected",
  "withdrawn",
];

interface PendingMove {
  app: ApplicationItem;
  targetStage: ApplicationStage;
}

export default function ApplicationsPipelinePage() {
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [jobFilter, setJobFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const [draggingId, setDraggingId] = useState<string | null>(null);
  const [dragOverStage, setDragOverStage] = useState<ApplicationStage | null>(null);
  const [pendingMove, setPendingMove] = useState<PendingMove | null>(null);
  const [decisionReason, setDecisionReason] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadPipeline = useCallback(async () => {
    setLoading(true);
    try {
      const q = jobFilter ? `?job_id=${jobFilter}&page_size=100` : "?page_size=100";
      const [appsRes, jobsRes] = await Promise.all([
        apiRequest<PaginatedResponse<ApplicationItem>>(`/applications${q}`),
        apiRequest<PaginatedResponse<JobItem>>("/jobs?page_size=100"),
      ]);
      setApplications(appsRes.items);
      setJobs(jobsRes.items);
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load pipeline."
      );
    } finally {
      setLoading(false);
    }
  }, [jobFilter]);

  useEffect(() => {
    void loadPipeline();
  }, [loadPipeline]);

  const requestMove = (app: ApplicationItem, targetStage: ApplicationStage) => {
    if (targetStage === app.stage) return;
    setPendingMove({ app, targetStage });
    setDecisionReason(
      `Manually moved to ${formatLabel(targetStage)} by recruiter.`
    );
  };

  const confirmMove = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pendingMove) return;
    setSubmitting(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<ApplicationItem>(
        `/applications/${pendingMove.app.id}/stage`,
        {
          method: "PATCH",
          body: {
            stage: pendingMove.targetStage,
            decision_reason:
              decisionReason.trim() ||
              `Manually moved to ${formatLabel(pendingMove.targetStage)} by recruiter.`,
          },
        }
      );
      const autoSummary =
        updated.autopilot_actions && updated.autopilot_actions.length > 0
          ? ` Autopilot: ${updated.autopilot_actions.join(" · ")}.`
          : "";
      setFeedback(
        `${pendingMove.app.candidate_name} moved to ${formatLabel(
          pendingMove.targetStage
        )} (audit logged).${autoSummary}`
      );
      setPendingMove(null);
      await loadPipeline();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Stage transition failed."
      );
    } finally {
      setSubmitting(false);
    }
  };

  const handleDrop = (targetStage: ApplicationStage) => {
    setDragOverStage(null);
    if (!draggingId) return;
    const app = applications.find((a) => a.id === draggingId);
    setDraggingId(null);
    if (app) requestMove(app, targetStage);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
            Applications Pipeline
          </h1>
          <p className="mt-0.5 text-sm text-[#63716A]">
            Drag cards across columns or use the accessible dropdown. Every
            transition requires human confirmation and is audit logged.
          </p>
        </div>
        <Select
          aria-label="Filter pipeline by job"
          className="sm:w-64"
          value={jobFilter}
          onChange={(e) => setJobFilter(e.target.value)}
        >
          <option value="">All jobs</option>
          {jobs.map((job) => (
            <option key={job.id} value={job.id}>
              {job.title}
            </option>
          ))}
        </Select>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {pendingMove && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="confirm-stage-title"
          className="fixed inset-0 z-50 flex items-center justify-center bg-[#102B25]/45 p-4 backdrop-blur-xs"
        >
          <Card className="w-full max-w-md space-y-4 p-6 shadow-xl">
            <div className="flex items-start justify-between gap-2">
              <div>
                <h2
                  id="confirm-stage-title"
                  className="text-base font-semibold text-[#172923]"
                >
                  Confirm Stage Change
                </h2>
                <p className="mt-0.5 text-xs text-[#63716A]">
                  Move <strong>{pendingMove.app.candidate_name}</strong> from{" "}
                  <Badge tone={statusBadgeTone(pendingMove.app.stage)}>
                    {formatLabel(pendingMove.app.stage)}
                  </Badge>{" "}
                  to{" "}
                  <Badge tone={statusBadgeTone(pendingMove.targetStage)}>
                    {formatLabel(pendingMove.targetStage)}
                  </Badge>
                </p>
              </div>
              <button
                type="button"
                aria-label="Cancel stage move"
                onClick={() => setPendingMove(null)}
                className="rounded-lg p-1 text-[#63716A] hover:bg-[#EDF2EC]"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <form onSubmit={(e) => void confirmMove(e)} className="space-y-4">
              <Field
                label="Recruiter reason (recorded in audit log)"
                required
              >
                <Input
                  required
                  value={decisionReason}
                  onChange={(e) => setDecisionReason(e.target.value)}
                />
              </Field>
              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setPendingMove(null)}
                >
                  Cancel
                </Button>
                <Button type="submit" loading={submitting}>
                  Confirm Move
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}

      {loading ? (
        <PageLoader label="Loading pipeline..." />
      ) : applications.length === 0 ? (
        <EmptyState
          icon={<KanbanSquare className="h-5 w-5" />}
          title="Pipeline is empty"
          description="Add candidates and link them to a job to begin moving applications through stages."
        />
      ) : (
        <div className="overflow-x-auto pb-4">
          <div className="grid min-w-[1160px] grid-cols-7 gap-3">
            {STAGES.map((stage) => {
              const items = applications.filter((a) => a.stage === stage);
              const isDropTarget = dragOverStage === stage;
              return (
                <div
                  key={stage}
                  onDragOver={(e) => {
                    e.preventDefault();
                    setDragOverStage(stage);
                  }}
                  onDragLeave={() => setDragOverStage(null)}
                  onDrop={() => handleDrop(stage)}
                  className={`flex min-h-[260px] flex-col rounded-xl border p-2.5 transition-colors ${
                    isDropTarget
                      ? "border-[#173B32] bg-[#EAF0E9]"
                      : "border-[#E1E6DF] bg-[#EAF0E9]/45"
                  }`}
                >
                  <div className="mb-2.5 flex items-center justify-between px-1">
                    <span className="text-xs font-semibold text-[#172923]">
                      {formatLabel(stage)}
                    </span>
                    <Badge tone={statusBadgeTone(stage)}>{items.length}</Badge>
                  </div>
                  <div className="space-y-2.5">
                    {items.length === 0 ? (
                      <div className="rounded-lg border border-dashed border-[#CED5CC] px-2 py-8 text-center text-[11px] text-[#89948D]">
                        Drop here
                      </div>
                    ) : (
                      items.map((app) => (
                        <Card
                          key={app.id}
                          draggable
                          onDragStart={() => setDraggingId(app.id)}
                          onDragEnd={() => {
                            setDraggingId(null);
                            setDragOverStage(null);
                          }}
                          className={`cursor-grab space-y-2 p-3 active:cursor-grabbing ${
                            draggingId === app.id ? "opacity-55" : ""
                          }`}
                        >
                          <div className="flex items-start justify-between gap-1.5">
                            <div className="min-w-0">
                              <p className="truncate text-xs font-semibold text-[#172923]">
                                {app.candidate_name}
                              </p>
                              <p className="truncate text-[11px] text-[#63716A]">
                                {app.job_title}
                              </p>
                            </div>
                            <GripVertical className="h-3.5 w-3.5 shrink-0 text-[#89948D]" />
                          </div>
                          {app.candidate_location && (
                            <p className="text-[11px] text-[#63716A]">
                              {app.candidate_location}
                            </p>
                          )}
                          <div className="flex items-center gap-1.5">
                            <Select
                              aria-label={`Move ${app.candidate_name} stage`}
                              className="h-7 px-2 text-[11px]"
                              value={app.stage}
                              onChange={(e) =>
                                requestMove(
                                  app,
                                  e.target.value as ApplicationStage
                                )
                              }
                            >
                              {STAGES.map((opt) => (
                                <option key={opt} value={opt}>
                                  {formatLabel(opt)}
                                </option>
                              ))}
                            </Select>
                            <Link
                              href={`/dashboard/communications?application_id=${app.id}&comm_type=status_update`}
                              aria-label={`Draft email for ${app.candidate_name}`}
                              title="Draft communication"
                              className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-[#E1E6DF] text-[#173B32] hover:bg-[#EDF2EC]"
                            >
                              <Mail className="h-3.5 w-3.5" />
                            </Link>
                          </div>
                        </Card>
                      ))
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
