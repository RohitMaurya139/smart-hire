"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Briefcase, Plus, Search, Sparkles, Trash2, UserPlus, X } from "lucide-react";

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
import { formatCurrencyRange, formatDate, formatLabel } from "@/lib/utils";
import type {
  EmploymentType,
  JobItem,
  JobStatus,
  PaginatedResponse,
  WorkMode,
} from "@/types/api";

interface DraftReq {
  label: string;
  importance: "required" | "preferred";
  weight: number;
}

interface RediscoveredCandidate {
  candidate_id: string;
  full_name: string;
  current_title: string | null;
  location: string | null;
  total_experience_years: number | null;
  skills: string[];
  similarity_score: number;
  similarity_percent: number;
  shared_skills: string[];
}

interface RediscoveryResult {
  job_id: string;
  job_title: string;
  provider: string;
  model: string;
  candidates_evaluated: number;
  results: RediscoveredCandidate[];
}

export default function JobsPage() {
  const { context } = useAuth();
  const canEdit =
    context?.role === "owner" ||
    context?.role === "admin" ||
    context?.role === "recruiter";
  const canDelete = context?.role === "owner" || context?.role === "admin";

  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [showCreate, setShowCreate] = useState(false);

  // Create form state
  const [title, setTitle] = useState("");
  const [department, setDepartment] = useState("");
  const [location, setLocation] = useState("");
  const [workMode, setWorkMode] = useState<WorkMode>("hybrid");
  const [employmentType, setEmploymentType] =
    useState<EmploymentType>("full_time");
  const [salaryMin, setSalaryMin] = useState("");
  const [salaryMax, setSalaryMax] = useState("");
  const [expMin, setExpMin] = useState("");
  const [expMax, setExpMax] = useState("");
  const [description, setDescription] = useState("");
  const [reqInput, setReqInput] = useState("");
  const [reqs, setReqs] = useState<DraftReq[]>([]);
  const [saving, setSaving] = useState(false);

  const [rediscoveryOpenId, setRediscoveryOpenId] = useState<string | null>(null);
  const [rediscoveryBusy, setRediscoveryBusy] = useState(false);
  const [rediscoveryData, setRediscoveryData] = useState<Record<string, RediscoveryResult>>({});

  const loadJobs = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({ page_size: "50" });
      if (search.trim()) params.set("search", search.trim());
      if (statusFilter) params.set("status", statusFilter);
      const res = await apiRequest<PaginatedResponse<JobItem>>(
        `/jobs?${params.toString()}`
      );
      setJobs(res.items);
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to load jobs."
      );
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter]);

  useEffect(() => {
    void loadJobs();
  }, [loadJobs]);

  const addRequirement = () => {
    const label = reqInput.trim();
    if (!label) return;
    setReqs((prev) => [...prev, { label, importance: "required", weight: 7 }]);
    setReqInput("");
  };

  const resetForm = () => {
    setTitle("");
    setDepartment("");
    setLocation("");
    setWorkMode("hybrid");
    setEmploymentType("full_time");
    setSalaryMin("");
    setSalaryMax("");
    setExpMin("");
    setExpMax("");
    setDescription("");
    setReqs([]);
    setReqInput("");
  };

  const handleCreate = async (e: React.FormEvent, initialStatus: JobStatus) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      await apiRequest<JobItem>("/jobs", {
        method: "POST",
        body: {
          title,
          department: department || null,
          location: location || null,
          work_mode: workMode,
          employment_type: employmentType,
          salary_min: salaryMin ? Number(salaryMin) : null,
          salary_max: salaryMax ? Number(salaryMax) : null,
          experience_min_years: expMin ? Number(expMin) : null,
          experience_max_years: expMax ? Number(expMax) : null,
          currency: context?.organization.default_currency ?? "INR",
          description,
          status: initialStatus,
          requirements: reqs.map((r, i) => ({
            category: "skill",
            label: r.label,
            importance: r.importance,
            weight: r.weight,
            sort_order: i,
          })),
        },
      });
      resetForm();
      setShowCreate(false);
      setFeedback(
        initialStatus === "published"
          ? "Job created and published."
          : "Job saved as draft."
      );
      await loadJobs();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to create job."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (jobId: string, status: JobStatus) => {
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/jobs/${jobId}/status`, {
        method: "POST",
        body: { status },
      });
      setFeedback(`Job status updated to ${formatLabel(status)}.`);
      await loadJobs();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Status update failed."
      );
    }
  };

  const handleRediscover = async (jobId: string) => {
    if (rediscoveryOpenId === jobId) {
      setRediscoveryOpenId(null);
      return;
    }
    setRediscoveryOpenId(jobId);
    setRediscoveryBusy(true);
    setError(null);
    try {
      const res = await apiRequest<RediscoveryResult>(
        `/jobs/${jobId}/rediscover-candidates?limit=8`
      );
      setRediscoveryData((prev) => ({ ...prev, [jobId]: res }));
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Talent rediscovery failed."
      );
    } finally {
      setRediscoveryBusy(false);
    }
  };

  const handleInviteCandidate = async (jobId: string, cand: RediscoveredCandidate) => {
    setError(null);
    setFeedback(null);
    try {
      const app = await apiRequest<{ autopilot_actions?: string[] }>("/applications", {
        method: "POST",
        body: {
          job_id: jobId,
          candidate_id: cand.candidate_id,
          source: "talent_rediscovery",
        },
      });
      const auto =
        app.autopilot_actions && app.autopilot_actions.length > 0
          ? ` Autopilot: ${app.autopilot_actions.join(" · ")}.`
          : "";
      setFeedback(`Added ${cand.full_name} to this job pipeline.${auto}`);
      setRediscoveryData((prev) => {
        const cur = prev[jobId];
        if (!cur) return prev;
        return {
          ...prev,
          [jobId]: {
            ...cur,
            results: cur.results.filter((r) => r.candidate_id !== cand.candidate_id),
          },
        };
      });
      await loadJobs();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to invite candidate."
      );
    }
  };

  const handleDelete = async (job: JobItem) => {
    if (!window.confirm(`Delete "${job.title}" and its linked applications?`)) {
      return;
    }
    setError(null);
    setFeedback(null);
    try {
      await apiRequest(`/jobs/${job.id}`, { method: "DELETE" });
      setFeedback("Job deleted.");
      await loadJobs();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to delete job."
      );
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-ink-900">
            Jobs
          </h1>
          <p className="mt-0.5 text-sm text-ink-500">
            Create structured job requirements and publish roles to the public
            job board.
          </p>
        </div>
        {canEdit && (
          <Button onClick={() => setShowCreate((v) => !v)}>
            {showCreate ? (
              <>
                <X className="h-4 w-4" /> Close form
              </>
            ) : (
              <>
                <Plus className="h-4 w-4" /> New Job
              </>
            )}
          </Button>
        )}
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {showCreate && (
        <Card className="p-6">
          <h2 className="mb-4 text-base font-semibold text-ink-900">
            Create Job Opening
          </h2>
          <form
            onSubmit={(e) => void handleCreate(e, "draft")}
            className="space-y-4"
          >
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <Field label="Job title" required>
                <Input
                  required
                  placeholder="Senior Python Engineer"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </Field>
              <Field label="Department">
                <Input
                  placeholder="Engineering"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                />
              </Field>
              <Field label="Location">
                <Input
                  placeholder="Bengaluru"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </Field>
              <Field label="Work mode">
                <Select
                  value={workMode}
                  onChange={(e) => setWorkMode(e.target.value as WorkMode)}
                >
                  <option value="hybrid">Hybrid</option>
                  <option value="remote">Remote</option>
                  <option value="onsite">Onsite</option>
                </Select>
              </Field>
              <Field label="Employment type">
                <Select
                  value={employmentType}
                  onChange={(e) =>
                    setEmploymentType(e.target.value as EmploymentType)
                  }
                >
                  <option value="full_time">Full Time</option>
                  <option value="part_time">Part Time</option>
                  <option value="contract">Contract</option>
                  <option value="internship">Internship</option>
                </Select>
              </Field>
              <div className="grid grid-cols-2 gap-2">
                <Field label="Min Exp (yrs)">
                  <Input
                    type="number"
                    min={0}
                    max={50}
                    value={expMin}
                    onChange={(e) => setExpMin(e.target.value)}
                  />
                </Field>
                <Field label="Max Exp (yrs)">
                  <Input
                    type="number"
                    min={0}
                    max={50}
                    value={expMax}
                    onChange={(e) => setExpMax(e.target.value)}
                  />
                </Field>
              </div>
              <Field label="Salary Min (optional, annual)">
                <Input
                  type="number"
                  min={0}
                  placeholder="1200000"
                  value={salaryMin}
                  onChange={(e) => setSalaryMin(e.target.value)}
                />
              </Field>
              <Field label="Salary Max (optional, annual)">
                <Input
                  type="number"
                  min={0}
                  placeholder="2200000"
                  value={salaryMax}
                  onChange={(e) => setSalaryMax(e.target.value)}
                />
              </Field>
            </div>

            <Field label="Role description">
              <Textarea
                rows={3}
                placeholder="Summarize the role, team scope, and expected outcomes..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </Field>

            <div className="space-y-2 rounded-lg border border-ink-200 bg-ink-50 p-4">
              <p className="text-xs font-semibold text-ink-800">
                Structured Requirements (used by Explainable Matching in Phase
                2)
              </p>
              <div className="flex gap-2">
                <Input
                  placeholder="Add requirement (e.g. FastAPI, PostgreSQL, B2B SaaS)"
                  value={reqInput}
                  onChange={(e) => setReqInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      addRequirement();
                    }
                  }}
                />
                <Button
                  type="button"
                  variant="secondary"
                  onClick={addRequirement}
                >
                  Add
                </Button>
              </div>
              {reqs.length > 0 && (
                <ul className="space-y-1.5 pt-2">
                  {reqs.map((r, idx) => (
                    <li
                      key={`${r.label}-${idx}`}
                      className="flex items-center justify-between gap-2 rounded-md border border-ink-200 bg-white px-3 py-1.5 text-xs"
                    >
                      <span className="font-medium text-ink-900">
                        {r.label}
                      </span>
                      <div className="flex items-center gap-2">
                        <select
                          value={r.importance}
                          onChange={(e) => {
                            const val = e.target.value as
                              | "required"
                              | "preferred";
                            setReqs((prev) =>
                              prev.map((item, i) =>
                                i === idx ? { ...item, importance: val } : item
                              )
                            );
                          }}
                          className="rounded border border-ink-200 px-2 py-0.5 text-xs"
                        >
                          <option value="required">Required</option>
                          <option value="preferred">Preferred</option>
                        </select>
                        <button
                          type="button"
                          onClick={() =>
                            setReqs((prev) => prev.filter((_, i) => i !== idx))
                          }
                          className="text-ink-400 hover:text-red-600"
                        >
                          <X className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="flex flex-wrap justify-end gap-2">
              <Button
                type="submit"
                variant="secondary"
                loading={saving}
                disabled={!title.trim()}
              >
                Save Draft
              </Button>
              <Button
                type="button"
                loading={saving}
                disabled={!title.trim()}
                onClick={(e) => void handleCreate(e, "published")}
              >
                Save &amp; Publish
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-ink-400" />
          <Input
            className="pl-9"
            placeholder="Search by title, department, or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Select
          className="sm:w-48"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All statuses</option>
          <option value="draft">Draft</option>
          <option value="published">Published</option>
          <option value="paused">Paused</option>
          <option value="closed">Closed</option>
          <option value="archived">Archived</option>
        </Select>
      </div>

      {loading ? (
        <PageLoader label="Loading jobs..." />
      ) : jobs.length === 0 ? (
        <EmptyState
          icon={<Briefcase className="h-5 w-5" />}
          title="No jobs found"
          description="Create your first opening to start tracking requirements and candidate pipelines."
          action={
            canEdit ? (
              <Button onClick={() => setShowCreate(true)}>
                <Plus className="h-4 w-4" /> New Job
              </Button>
            ) : undefined
          }
        />
      ) : (
        <div className="space-y-3">
          {jobs.map((job) => (
            <Card key={job.id} className="p-5">
              <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                <div className="min-w-0 space-y-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="text-base font-semibold text-ink-900">
                      {job.title}
                    </h3>
                    <Badge tone={statusBadgeTone(job.status)}>
                      {formatLabel(job.status)}
                    </Badge>
                    <Badge tone="neutral">{formatLabel(job.work_mode)}</Badge>
                  </div>
                  <p className="text-xs text-ink-500">
                    {job.department ?? "General"} ·{" "}
                    {job.location ?? "Location flexible"} ·{" "}
                    {formatCurrencyRange(
                      job.salary_min,
                      job.salary_max,
                      job.currency
                    )}{" "}
                    · {job.application_count} applicant
                    {job.application_count === 1 ? "" : "s"} · Created{" "}
                    {formatDate(job.created_at)}
                  </p>
                  {job.requirements.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {job.requirements.map((req, idx) => (
                        <Badge
                          key={req.id ?? idx}
                          tone={
                            req.importance === "required" ? "blue" : "neutral"
                          }
                        >
                          {req.label}
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>

                {canEdit && (
                  <div className="flex shrink-0 flex-wrap items-center gap-2">
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => void handleRediscover(job.id)}
                    >
                      <Sparkles className="h-3.5 w-3.5 text-[#B79A62]" />
                      {rediscoveryOpenId === job.id ? "Hide Matches" : "Rediscover Talent"}
                    </Button>
                    <Select
                      aria-label={`Change status for ${job.title}`}
                      className="w-36"
                      value={job.status}
                      onChange={(e) =>
                        void handleStatusChange(
                          job.id,
                          e.target.value as JobStatus
                        )
                      }
                    >
                      <option value="draft">Draft</option>
                      <option value="published">Published</option>
                      <option value="paused">Paused</option>
                      <option value="closed">Closed</option>
                      <option value="archived">Archived</option>
                    </Select>
                    {canDelete && (
                      <Button
                        variant="ghost"
                        size="sm"
                        aria-label={`Delete ${job.title}`}
                        onClick={() => void handleDelete(job)}
                      >
                        <Trash2 className="h-4 w-4 text-ink-500 hover:text-red-600" />
                      </Button>
                    )}
                  </div>
                )}
              </div>

              {rediscoveryOpenId === job.id && (
                <div className="mt-4 rounded-xl border border-[#E1E6DF] bg-[#EAF0E9]/45 p-4">
                  <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <p className="text-xs font-semibold text-[#172923]">
                        Rediscovered Past Candidates (Semantic Embeddings)
                      </p>
                      <p className="text-[11px] text-[#63716A]">
                        Bias-free similarity over role title, skills &amp; summary — never
                        auto-adds without your click.
                      </p>
                    </div>
                    {rediscoveryData[job.id] && (
                      <Badge tone="neutral">
                        {rediscoveryData[job.id].provider} · {rediscoveryData[job.id].model}
                      </Badge>
                    )}
                  </div>

                  {rediscoveryBusy && !rediscoveryData[job.id] ? (
                    <p className="py-4 text-center text-xs text-[#63716A]">
                      Computing semantic similarity...
                    </p>
                  ) : !rediscoveryData[job.id] ||
                    rediscoveryData[job.id].results.length === 0 ? (
                    <p className="py-4 text-center text-xs text-[#63716A]">
                      No additional unlinked candidates in your workspace yet.
                    </p>
                  ) : (
                    <div className="divide-y divide-[#E1E6DF] rounded-lg border border-[#E1E6DF] bg-white">
                      {rediscoveryData[job.id].results.map((cand) => (
                        <div
                          key={cand.candidate_id}
                          className="flex flex-col gap-2 px-3.5 py-2.5 sm:flex-row sm:items-center sm:justify-between"
                        >
                          <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="text-xs font-semibold text-[#172923]">
                                {cand.full_name}
                              </span>
                              <Badge tone="green">
                                {cand.similarity_percent}% similarity
                              </Badge>
                            </div>
                            <p className="mt-0.5 text-[11px] text-[#63716A]">
                              {cand.current_title ?? "Role unlisted"} ·{" "}
                              {cand.location ?? "Location unlisted"}
                            </p>
                            {cand.shared_skills.length > 0 && (
                              <div className="mt-1 flex flex-wrap gap-1">
                                {cand.shared_skills.map((sk) => (
                                  <Badge key={sk} tone="purple">
                                    {sk}
                                  </Badge>
                                ))}
                              </div>
                            )}
                          </div>
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() => void handleInviteCandidate(job.id, cand)}
                          >
                            <UserPlus className="h-3.5 w-3.5" /> Invite to Job
                          </Button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
