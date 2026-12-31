"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileSearch,
  HelpCircle,
  RefreshCw,
  SearchCheck,
  Trash2,
  Upload,
} from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  PageLoader,
  Select,
  statusBadgeTone,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { ApiError, apiFormRequest, apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type {
  ApplicationItem,
  ApplicationStage,
  CandidateItem,
  JobItem,
  PaginatedResponse,
} from "@/types/api";

interface BulkResumeItemResult {
  filename: string;
  status: string;
  resume_id: string | null;
  candidate_id: string | null;
  candidate_name: string | null;
  application_id: string | null;
  stage: string | null;
  coverage_percent: number | null;
  evidence_found: number;
  needs_verification: number;
  not_found: number;
  skills_count: number;
  error: string | null;
}

interface BulkUploadResponse {
  job_id: string;
  job_title: string;
  total_files: number;
  succeeded: number;
  needs_review: number;
  failed: number;
  items: BulkResumeItemResult[];
}

interface ResumeFileItem {
  id: string;
  candidate_id: string;
  original_filename: string;
  mime_type: string;
  file_size_bytes: number;
  processing_status: string;
  processing_error: string | null;
  extracted_text: string | null;
  parser_metadata: {
    format?: string;
    page_count?: number;
    provider?: string;
    model?: string;
    uncertain_fields?: string[];
    warnings?: string[];
    skills_count?: number;
  };
  created_at: string;
}

interface ParsedDetail {
  resume: ResumeFileItem;
  skills: Array<{
    id: string;
    skill_name: string;
    evidence_excerpt: string | null;
    confidence: number | null;
  }>;
  experiences: Array<{
    id: string;
    company: string;
    title: string;
    evidence_excerpt: string | null;
  }>;
  education: Array<{
    id: string;
    institution: string;
    graduation_year: string | null;
    evidence_excerpt: string | null;
  }>;
}

interface MatchingEvidenceItem {
  id: string;
  requirement_label: string;
  importance: string;
  weight: number;
  evidence_status: "evidence_found" | "not_found" | "needs_verification";
  evidence_excerpt: string | null;
  source_reference: string | null;
  explanation: string;
}

interface MatchingRunItem {
  id: string;
  ai_provider: string;
  ai_model: string;
  coverage_percent: number;
  summary: string;
  uncertainty_notes: string;
  prompt_version: string;
  created_at: string;
  evidence_items: MatchingEvidenceItem[];
}

export default function ResumeIntelligencePage() {
  const { context } = useAuth();
  const canDelete = context?.role === "owner" || context?.role === "admin";

  const [resumes, setResumes] = useState<ResumeFileItem[]>([]);
  const [candidates, setCandidates] = useState<CandidateItem[]>([]);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [selectedDetail, setSelectedDetail] = useState<ParsedDetail | null>(null);
  const [selectedAppId, setSelectedAppId] = useState("");
  const [matchRuns, setMatchRuns] = useState<MatchingRunItem[]>([]);

  const [bulkJobId, setBulkJobId] = useState("");
  const [bulkFiles, setBulkFiles] = useState<File[]>([]);
  const [dragActive, setDragActive] = useState(false);
  const [bulkBusy, setBulkBusy] = useState(false);
  const [bulkResult, setBulkResult] = useState<BulkUploadResponse | null>(null);

  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadCandidateId, setUploadCandidateId] = useState("");
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [matchingBusy, setMatchingBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const [resList, candRes, appRes, jobRes] = await Promise.all([
        apiRequest<ResumeFileItem[]>("/resumes"),
        apiRequest<PaginatedResponse<CandidateItem>>("/candidates?page_size=100"),
        apiRequest<PaginatedResponse<ApplicationItem>>("/applications?page_size=100"),
        apiRequest<PaginatedResponse<JobItem>>("/jobs?page_size=100"),
      ]);
      setResumes(resList);
      setCandidates(candRes.items);
      setApplications(appRes.items);
      setJobs(jobRes.items);
      if (jobRes.items.length > 0 && !bulkJobId) {
        setBulkJobId(jobRes.items[0].id);
      }
      if (appRes.items.length > 0 && !selectedAppId) {
        setSelectedAppId(appRes.items[0].id);
      }
      setError(null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load resumes.");
    } finally {
      setLoading(false);
    }
  }, [selectedAppId, bulkJobId]);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  useEffect(() => {
    if (!selectedAppId) {
      setMatchRuns([]);
      return;
    }
    apiRequest<MatchingRunItem[]>(`/matching/applications/${selectedAppId}`)
      .then(setMatchRuns)
      .catch(() => setMatchRuns([]));
  }, [selectedAppId]);

  const openDetail = async (id: string) => {
    try {
      const detail = await apiRequest<ParsedDetail>(`/resumes/${id}`);
      setSelectedDetail(detail);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to load parsed profile.");
    }
  };

  const handleBulkSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!bulkJobId || bulkFiles.length === 0) return;
    setBulkBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const fd = new FormData();
      fd.append("job_id", bulkJobId);
      for (const file of bulkFiles) {
        fd.append("files", file);
      }
      const res = await apiFormRequest<BulkUploadResponse>("/resumes/bulk-upload", fd);
      setBulkResult(res);
      setBulkFiles([]);
      setFeedback(
        `Batch complete for ${res.job_title}: ${res.succeeded} completed, ${res.needs_review} needs review, ${res.failed} failed.`
      );
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Bulk upload failed.");
    } finally {
      setBulkBusy(false);
    }
  };

  const handleTriageMove = async (
    item: BulkResumeItemResult,
    stage: ApplicationStage
  ) => {
    if (!item.application_id) return;
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<ApplicationItem>(
        `/applications/${item.application_id}/stage`,
        {
          method: "PATCH",
          body: {
            stage,
            decision_reason: `Approved from bulk triage queue to ${formatLabel(stage)}.`,
          },
        }
      );
      setBulkResult((prev) =>
        prev
          ? {
              ...prev,
              items: prev.items.map((row) =>
                row.application_id === item.application_id ? { ...row, stage } : row
              ),
            }
          : prev
      );
      const auto =
        updated.autopilot_actions && updated.autopilot_actions.length > 0
          ? ` Autopilot: ${updated.autopilot_actions.join(" · ")}.`
          : "";
      setFeedback(
        `${item.candidate_name ?? item.filename} moved to ${formatLabel(stage)}.${auto}`
      );
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Stage update failed.");
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) {
      setError("Please select a PDF or DOCX resume file.");
      return;
    }
    setUploading(true);
    setError(null);
    setFeedback(null);
    try {
      const fd = new FormData();
      fd.append("file", uploadFile);
      if (uploadCandidateId) fd.append("candidate_id", uploadCandidateId);
      fd.append("auto_parse", "true");
      const created = await apiFormRequest<ResumeFileItem>("/resumes/upload", fd);
      setUploadFile(null);
      setFeedback(`Uploaded & processed "${created.original_filename}" (${formatLabel(created.processing_status)}).`);
      await loadAll();
      await openDetail(created.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleReparse = async (id: string) => {
    setError(null);
    setFeedback(null);
    try {
      const detail = await apiRequest<ParsedDetail>(`/resumes/${id}/parse`, { method: "POST" });
      setSelectedDetail(detail);
      setFeedback("Resume re-parsed using configured AI provider.");
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Re-parse failed.");
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm("Delete this resume file from storage and database?")) return;
    try {
      await apiRequest(`/resumes/${id}`, { method: "DELETE" });
      if (selectedDetail?.resume.id === id) setSelectedDetail(null);
      setFeedback("Resume deleted.");
      await loadAll();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Delete failed.");
    }
  };

  const handleRunMatch = async () => {
    if (!selectedAppId) return;
    setMatchingBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const run = await apiRequest<MatchingRunItem>(
        `/matching/applications/${selectedAppId}/run`,
        { method: "POST" }
      );
      setMatchRuns((prev) => [run, ...prev]);
      setFeedback("Explainable matching report generated (decision-support only).");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Matching failed.");
    } finally {
      setMatchingBusy(false);
    }
  };

  if (loading) return <PageLoader label="Loading Resume Intelligence..." />;

  const latestRun = matchRuns[0] ?? null;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
          Resume Intelligence
        </h1>
        <p className="mt-0.5 text-sm text-ink-600">
          Upload PDF or DOCX resumes, inspect extracted evidence, and run
          explainable requirement matching. Missing details are labeled unknown
          — never negative claims.
        </p>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {/* Bulk Resume Upload & Triage Queue */}
      <Card className="space-y-4 p-6">
        <div className="flex flex-col gap-1">
          <div className="flex items-center gap-2">
            <Upload className="h-4 w-4 text-[#B79A62]" />
            <h2 className="text-sm font-semibold text-ink-900">
              Bulk Resume Upload &amp; Triage Queue (up to 50 files)
            </h2>
          </div>
          <p className="text-xs text-ink-600">
            Drop multiple PDF/DOCX resumes onto a job. SmartHire validates,
            extracts, parses, and matches each file independently, then displays
            an evidence-sorted table for 1-click human review.
          </p>
        </div>

        <form onSubmit={(e) => void handleBulkSubmit(e)} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-3 sm:items-end">
            <Field label="Target job" required>
              <Select
                required
                value={bulkJobId}
                onChange={(e) => setBulkJobId(e.target.value)}
              >
                <option value="">Select job...</option>
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>
                    {j.title}
                  </option>
                ))}
              </Select>
            </Field>
            <div className="sm:col-span-2">
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragActive(true);
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={(e) => {
                  e.preventDefault();
                  setDragActive(false);
                  const dropped = Array.from(e.dataTransfer.files);
                  if (dropped.length > 0) {
                    setBulkFiles((prev) => [...prev, ...dropped].slice(0, 50));
                  }
                }}
                className={`flex flex-wrap items-center justify-between gap-3 rounded-xl border border-dashed px-4 py-3 text-xs transition-colors ${
                  dragActive
                    ? "border-forest dark:border-sage bg-soft-green"
                    : "border-border bg-soft-surface/70"
                }`}
              >
                <div className="min-w-0">
                  <p className="font-medium text-ink-900">
                    {bulkFiles.length > 0
                      ? `${bulkFiles.length} file${bulkFiles.length === 1 ? "" : "s"} queued`
                      : "Drag & drop PDF/DOCX files here"}
                  </p>
                  <p className="text-[11px] text-ink-600">
                    Partial failures are isolated so valid resumes always finish.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {bulkFiles.length > 0 && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={() => setBulkFiles([])}
                    >
                      Clear
                    </Button>
                  )}
                  <label className="cursor-pointer rounded-lg border border-border bg-white px-3 py-1.5 font-medium text-forest dark:text-sage hover:bg-hover-surface">
                    Browse Files
                    <input
                      type="file"
                      multiple
                      accept=".pdf,.docx"
                      className="sr-only"
                      onChange={(e) => {
                        const picked = Array.from(e.target.files ?? []);
                        if (picked.length > 0) {
                          setBulkFiles((prev) => [...prev, ...picked].slice(0, 50));
                        }
                        e.target.value = "";
                      }}
                    />
                  </label>
                </div>
              </div>
            </div>
          </div>

          <div className="flex justify-end">
            <Button
              type="submit"
              loading={bulkBusy}
              disabled={!bulkJobId || bulkFiles.length === 0}
            >
              Process Batch &amp; Triage
            </Button>
          </div>
        </form>

        {bulkResult && (
          <div className="space-y-3 border-t border-border pt-4">
            <div className="flex flex-wrap gap-2 text-xs">
              <Badge tone="neutral">Total: {bulkResult.total_files}</Badge>
              <Badge tone="green">Completed: {bulkResult.succeeded}</Badge>
              <Badge tone="amber">Needs Review: {bulkResult.needs_review}</Badge>
              <Badge tone="red">Failed: {bulkResult.failed}</Badge>
            </div>
            <div className="overflow-x-auto rounded-xl border border-border">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-border bg-soft-green/55 font-semibold uppercase tracking-wide text-ink-600">
                  <tr>
                    <th className="px-3 py-2.5">Candidate / File</th>
                    <th className="px-3 py-2.5">Status</th>
                    <th className="px-3 py-2.5">Coverage</th>
                    <th className="px-3 py-2.5">Evidence (F / V / M)</th>
                    <th className="px-3 py-2.5 text-right">Human Decision</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/70">
                  {bulkResult.items.map((item, idx) => (
                    <tr key={`${item.filename}-${idx}`}>
                      <td className="px-3 py-2.5">
                        <p className="font-semibold text-ink-900">
                          {item.candidate_name ?? item.filename}
                        </p>
                        <p className="text-[11px] text-ink-600">
                          {item.error ?? `${item.filename} · ${item.skills_count} skills`}
                        </p>
                      </td>
                      <td className="px-3 py-2.5">
                        <Badge
                          tone={
                            item.status === "failed"
                              ? "red"
                              : item.status === "needs_review"
                              ? "amber"
                              : "green"
                          }
                        >
                          {formatLabel(item.status)}
                        </Badge>
                      </td>
                      <td className="px-3 py-2.5 font-semibold text-ink-900">
                        {item.coverage_percent != null
                          ? `${item.coverage_percent}%`
                          : "—"}
                      </td>
                      <td className="px-3 py-2.5 text-ink-600">
                        {item.status === "failed"
                          ? "—"
                          : `${item.evidence_found} / ${item.needs_verification} / ${item.not_found}`}
                      </td>
                      <td className="px-3 py-2.5 text-right">
                        {item.application_id && (
                          <div className="inline-flex items-center gap-1.5">
                            {item.stage && item.stage !== "applied" && (
                              <Badge tone={statusBadgeTone(item.stage)}>
                                {formatLabel(item.stage)}
                              </Badge>
                            )}
                            <Button
                              variant="secondary"
                              size="sm"
                              onClick={() => void handleTriageMove(item, "shortlisted")}
                            >
                              Shortlist
                            </Button>
                            <Button
                              size="sm"
                              onClick={() => void handleTriageMove(item, "interview")}
                            >
                              Interview
                            </Button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </Card>

      {/* Single Upload card */}
      <Card className="p-6">
        <div className="mb-4 flex items-center gap-2">
          <Upload className="h-4 w-4 text-forest dark:text-sage" />
          <h2 className="text-sm font-semibold text-ink-900">
            Upload Resume (PDF or DOCX, max 5 MB)
          </h2>
        </div>
        <form
          onSubmit={(e) => void handleUpload(e)}
          className="flex flex-col gap-3 sm:flex-row sm:items-end"
        >
          <div className="flex-1">
            <Field label="Resume file" required>
              <input
                type="file"
                accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                onChange={(e) => setUploadFile(e.target.files?.[0] ?? null)}
                className="block w-full rounded-lg border border-border bg-white px-3 py-1.5 text-xs text-ink-900 file:mr-3 file:rounded file:border-0 file:bg-soft-green file:px-3 file:py-1 file:text-xs file:font-medium file:text-forest dark:text-sage"
              />
            </Field>
          </div>
          <div className="sm:w-64">
            <Field label="Link to candidate (optional)">
              <Select
                value={uploadCandidateId}
                onChange={(e) => setUploadCandidateId(e.target.value)}
              >
                <option value="">Auto-create from resume</option>
                {candidates.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.full_name}
                  </option>
                ))}
              </Select>
            </Field>
          </div>
          <Button type="submit" loading={uploading} disabled={!uploadFile}>
            Upload &amp; Parse
          </Button>
        </form>
      </Card>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Resume List */}
        <div className="space-y-3 lg:col-span-5">
          <h2 className="text-sm font-semibold text-ink-900">
            Uploaded Resumes ({resumes.length})
          </h2>
          {resumes.length === 0 ? (
            <EmptyState
              icon={<FileSearch className="h-5 w-5" />}
              title="No resumes uploaded yet"
              description="Upload a synthetic PDF or DOCX resume to test extraction and evidence parsing."
            />
          ) : (
            resumes.map((r) => (
              <Card
                key={r.id}
                onClick={() => void openDetail(r.id)}
                className={`cursor-pointer p-4 transition-colors hover:border-focus-ring ${
                  selectedDetail?.resume.id === r.id ? "border-forest dark:border-sage ring-1 ring-forest/30" : ""
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-ink-900">
                      {r.original_filename}
                    </p>
                    <p className="mt-0.5 text-xs text-ink-600">
                      {Math.max(1, Math.round(r.file_size_bytes / 1024))} KB ·{" "}
                      {formatDate(r.created_at)}
                    </p>
                  </div>
                  <Badge tone={statusBadgeTone(r.processing_status === "needs_review" ? "paused" : r.processing_status)}>
                    {formatLabel(r.processing_status)}
                  </Badge>
                </div>
                {r.parser_metadata.provider && (
                  <p className="mt-2 text-[11px] text-ink-600">
                    Parsed via <span className="font-medium">{r.parser_metadata.provider}</span> ·{" "}
                    {r.parser_metadata.skills_count ?? 0} skill(s) extracted
                  </p>
                )}
              </Card>
            ))
          )}
        </div>

        {/* Parsed Profile Inspector */}
        <div className="lg:col-span-7">
          {!selectedDetail ? (
            <EmptyState
              icon={<FileSearch className="h-5 w-5" />}
              title="Select a resume to inspect"
              description="Click any uploaded resume on the left to review parsed skills, provenance excerpts, and raw extracted text."
            />
          ) : (
            <Card className="space-y-4 p-6">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-border pb-4">
                <div>
                  <h3 className="text-base font-semibold text-ink-900">
                    {selectedDetail.resume.original_filename}
                  </h3>
                  <p className="text-xs text-ink-600">
                    Status: {formatLabel(selectedDetail.resume.processing_status)} · Provider:{" "}
                    {selectedDetail.resume.parser_metadata.provider ?? "—"} (
                    {selectedDetail.resume.parser_metadata.model ?? "—"})
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => void handleReparse(selectedDetail.resume.id)}
                  >
                    <RefreshCw className="h-3.5 w-3.5" /> Re-parse
                  </Button>
                  {canDelete && (
                    <Button
                      variant="ghost"
                      size="sm"
                      aria-label="Delete resume"
                      onClick={() => void handleDelete(selectedDetail.resume.id)}
                    >
                      <Trash2 className="h-4 w-4 text-[#C75A55]" />
                    </Button>
                  )}
                </div>
              </div>

              {selectedDetail.resume.parser_metadata.uncertain_fields &&
                selectedDetail.resume.parser_metadata.uncertain_fields.length > 0 && (
                  <Alert
                    tone="info"
                    message={`Needs human review — missing/uncertain fields: ${selectedDetail.resume.parser_metadata.uncertain_fields.join(", ")}`}
                  />
                )}

              <div>
                <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-600">
                  Extracted Skills &amp; Evidence ({selectedDetail.skills.length})
                </h4>
                {selectedDetail.skills.length === 0 ? (
                  <p className="text-xs text-ink-600">No skills automatically extracted.</p>
                ) : (
                  <div className="space-y-1.5">
                    {selectedDetail.skills.map((s) => (
                      <div
                        key={s.id}
                        className="rounded-lg border border-border bg-soft-surface/60 px-3 py-2 text-xs"
                      >
                        <span className="font-semibold text-ink-900">{s.skill_name}</span>
                        {s.evidence_excerpt && (
                          <p className="mt-0.5 text-[11px] text-ink-600">
                            “{s.evidence_excerpt}”
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {selectedDetail.resume.extracted_text && (
                <div>
                  <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-ink-600">
                    Extracted Raw Text Preview
                  </h4>
                  <pre className="max-h-48 overflow-auto whitespace-pre-wrap rounded-lg border border-border bg-soft-surface/70 p-3 font-mono text-[11px] text-ink-900">
                    {selectedDetail.resume.extracted_text}
                  </pre>
                </div>
              )}
            </Card>
          )}
        </div>
      </div>

      {/* Explainable Job-Relevance Matching */}
      <Card className="space-y-5 p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="flex items-center gap-2">
              <SearchCheck className="h-4 w-4 text-forest dark:text-sage" />
              <h2 className="text-sm font-semibold text-ink-900">
                Explainable Requirement Matching (Decision-Support Only)
              </h2>
            </div>
            <p className="mt-0.5 text-xs text-ink-600">
              Evaluates each structured job requirement against documented resume
              evidence — never auto-rejects or auto-shortlists.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Select
              className="w-64"
              value={selectedAppId}
              onChange={(e) => setSelectedAppId(e.target.value)}
            >
              <option value="">Select application...</option>
              {applications.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.candidate_name} — {a.job_title}
                </option>
              ))}
            </Select>
            <Button
              onClick={() => void handleRunMatch()}
              loading={matchingBusy}
              disabled={!selectedAppId}
            >
              Run Matching
            </Button>
          </div>
        </div>

        {!latestRun ? (
          <p className="text-xs text-ink-600">
            No matching run recorded yet for the selected application. Click{" "}
            <span className="font-medium text-ink-900">Run Matching</span> to
            generate an evidence breakdown.
          </p>
        ) : (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border bg-soft-green/70 p-4">
              <div>
                <p className="text-sm font-semibold text-ink-900">
                  Requirement Coverage: {latestRun.coverage_percent}%
                </p>
                <p className="mt-0.5 text-xs text-ink-600">{latestRun.summary}</p>
              </div>
              <Badge tone="neutral">
                {latestRun.ai_provider} · {latestRun.ai_model}
              </Badge>
            </div>

            <div className="divide-y divide-border/70 rounded-xl border border-border">
              {latestRun.evidence_items.map((item) => {
                const Icon =
                  item.evidence_status === "evidence_found"
                    ? CheckCircle2
                    : item.evidence_status === "needs_verification"
                    ? AlertCircle
                    : HelpCircle;
                const tone =
                  item.evidence_status === "evidence_found"
                    ? "green"
                    : item.evidence_status === "needs_verification"
                    ? "amber"
                    : "neutral";
                return (
                  <div
                    key={item.id}
                    className="flex flex-col gap-2 p-4 sm:flex-row sm:items-start sm:justify-between"
                  >
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-ink-900">
                        {item.requirement_label}{" "}
                        <span className="font-normal text-ink-600">
                          ({formatLabel(item.importance)}, wt {item.weight})
                        </span>
                      </p>
                      <p className="mt-1 text-xs text-ink-600">
                        {item.explanation}
                      </p>
                      {item.evidence_excerpt && (
                        <p className="mt-1 text-[11px] italic text-forest dark:text-sage">
                          “{item.evidence_excerpt}”
                        </p>
                      )}
                    </div>
                    <Badge tone={tone} className="shrink-0 gap-1">
                      <Icon className="h-3 w-3" />
                      {formatLabel(item.evidence_status)}
                    </Badge>
                  </div>
                );
              })}
            </div>
            <p className="text-[11px] text-ink-600">
              {latestRun.uncertainty_notes}
            </p>
          </div>
        )}
      </Card>
    </div>
  );
}
