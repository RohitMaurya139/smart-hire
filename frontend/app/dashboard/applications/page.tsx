"use client";

import React, { useCallback, useEffect, useState } from "react";
import { KanbanSquare } from "lucide-react";

import {
  Alert,
  Badge,
  Card,
  EmptyState,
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

export default function ApplicationsPipelinePage() {
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [jobFilter, setJobFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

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

  const moveStage = async (app: ApplicationItem, stage: ApplicationStage) => {
    if (stage === app.stage) return;
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/applications/${app.id}/stage`, {
        method: "PATCH",
        body: {
          stage,
          decision_reason: `Manually moved to ${formatLabel(stage)} by recruiter.`,
        },
      });
      setFeedback(
        `${app.candidate_name} moved to ${formatLabel(stage)} (audit logged).`
      );
      await loadPipeline();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Stage transition failed."
      );
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-ink-900">
            Applications Pipeline
          </h1>
          <p className="mt-0.5 text-sm text-ink-500">
            Every stage transition is strictly human-controlled and recorded in
            the organization audit log.
          </p>
        </div>
        <Select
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
          <div className="grid min-w-[1120px] grid-cols-7 gap-3">
            {STAGES.map((stage) => {
              const items = applications.filter((a) => a.stage === stage);
              return (
                <div
                  key={stage}
                  className="flex flex-col rounded-xl border border-ink-200 bg-ink-100/60 p-2.5"
                >
                  <div className="mb-2.5 flex items-center justify-between px-1">
                    <span className="text-xs font-semibold text-ink-700">
                      {formatLabel(stage)}
                    </span>
                    <Badge tone={statusBadgeTone(stage)}>{items.length}</Badge>
                  </div>
                  <div className="space-y-2.5">
                    {items.length === 0 ? (
                      <div className="rounded-lg border border-dashed border-ink-300 px-2 py-6 text-center text-[11px] text-ink-400">
                        None
                      </div>
                    ) : (
                      items.map((app) => (
                        <Card key={app.id} className="space-y-2 p-3">
                          <div>
                            <p className="truncate text-xs font-semibold text-ink-900">
                              {app.candidate_name}
                            </p>
                            <p className="truncate text-[11px] text-ink-500">
                              {app.job_title}
                            </p>
                          </div>
                          {app.candidate_location && (
                            <p className="text-[11px] text-ink-500">
                              {app.candidate_location}
                            </p>
                          )}
                          <Select
                            aria-label={`Move ${app.candidate_name} stage`}
                            className="h-7 px-2 text-[11px]"
                            value={app.stage}
                            onChange={(e) =>
                              void moveStage(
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
