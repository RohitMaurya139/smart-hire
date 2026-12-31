"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { GripVertical, KanbanSquare, Mail } from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Dialog,
  EmptyState,
  Field,
  Input,
  PageLoader,
  Select,
  statusBadgeTone,
} from "@/components/ui/primitives";
import { ApiError, apiRequest } from "@/lib/api";
import { cn, formatLabel } from "@/lib/utils";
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
  const [dragOverStage, setDragOverStage] = useState<ApplicationStage | null>(
    null
  );
  const [pendingMove, setPendingMove] = useState<PendingMove | null>(null);
  const [decisionReason, setDecisionReason] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadPipeline = useCallback(async () => {
    setLoading(true);
    try {
      const q = jobFilter
        ? `?job_id=${jobFilter}&page_size=100`
        : "?page_size=100";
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
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Hiring Flow
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            Applications Pipeline
          </h1>
          <p className="mt-1 text-sm text-ink-600">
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

      <Dialog
        open={Boolean(pendingMove)}
        onClose={() => setPendingMove(null)}
        title="Confirm Stage Change"
        description={
          pendingMove
            ? `Move ${pendingMove.app.candidate_name} from ${formatLabel(
                pendingMove.app.stage
              )} to ${formatLabel(pendingMove.targetStage)}.`
            : undefined
        }
        maxWidth="max-w-md"
      >
        {pendingMove && (
          <form onSubmit={(e) => void confirmMove(e)} className="space-y-4">
            <div className="flex items-center gap-2 text-xs">
              <Badge tone={statusBadgeTone(pendingMove.app.stage)}>
                {formatLabel(pendingMove.app.stage)}
              </Badge>
              <span className="text-ink-500">→</span>
              <Badge tone={statusBadgeTone(pendingMove.targetStage)}>
                {formatLabel(pendingMove.targetStage)}
              </Badge>
            </div>
            <Field label="Recruiter reason (recorded in audit log)" required>
              <Input
                required
                value={decisionReason}
                onChange={(e) => setDecisionReason(e.target.value)}
              />
            </Field>
            <div className="flex justify-end gap-2.5 pt-2">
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
        )}
      </Dialog>

      {loading ? (
        <PageLoader label="Loading pipeline..." />
      ) : applications.length === 0 ? (
        <EmptyState
          icon={<KanbanSquare className="h-5 w-5" />}
          title="Pipeline is empty"
          description="Add candidates and link them to a job to begin moving applications through stages."
        />
      ) : (
        <div className="scrollbar-none overflow-x-auto pb-4">
          <div className="grid min-w-[1220px] grid-cols-7 gap-3.5">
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
                  className={cn(
                    "flex min-h-[290px] flex-col rounded-card p-3 transition-all duration-150",
                    isDropTarget
                      ? "nm-inset ring-2 ring-forest/45 dark:ring-sage/50"
                      : "nm-inset"
                  )}
                >
                  <div className="mb-3 flex items-center justify-between px-1">
                    <span className="text-xs font-bold text-ink-900">
                      {formatLabel(stage)}
                    </span>
                    <Badge tone={statusBadgeTone(stage)}>{items.length}</Badge>
                  </div>
                  <div className="space-y-3">
                    {items.length === 0 ? (
                      <div className="rounded-input border border-dashed border-border px-2 py-8 text-center text-[11px] font-medium text-ink-400">
                        Drop here
                      </div>
                    ) : (
                      items.map((app) => (
                        <div
                          key={app.id}
                          draggable
                          onDragStart={() => setDraggingId(app.id)}
                          onDragEnd={() => {
                            setDraggingId(null);
                            setDragOverStage(null);
                          }}
                          className={cn(
                            "nm-raised-sm cursor-grab space-y-2.5 rounded-input p-3.5 transition-all duration-150 hover:-translate-y-0.5 active:cursor-grabbing",
                            draggingId === app.id && "opacity-50"
                          )}
                        >
                          <div className="flex items-start justify-between gap-1.5">
                            <div className="min-w-0">
                              <p className="truncate text-xs font-semibold text-ink-900">
                                {app.candidate_name}
                              </p>
                              <p className="truncate text-[11px] text-ink-500">
                                {app.job_title}
                              </p>
                            </div>
                            <GripVertical className="h-3.5 w-3.5 shrink-0 text-ink-400" />
                          </div>
                          {app.candidate_location && (
                            <p className="text-[11px] text-ink-500">
                              {app.candidate_location}
                            </p>
                          )}
                          <div className="flex items-center gap-1.5 pt-0.5">
                            <Select
                              aria-label={`Move ${app.candidate_name} stage`}
                              className="h-8 rounded-btn px-2 text-[11px]"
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
                              className="nm-raised-sm nm-pressed inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-btn text-forest hover:bg-hover-surface dark:text-sage"
                            >
                              <Mail className="h-3.5 w-3.5" />
                            </Link>
                          </div>
                        </div>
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
