"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  ArrowLeft,
  Briefcase,
  CheckCircle2,
  Download,
  Mail,
  MapPin,
  Plus,
  Search,
  Trash2,
  Users,
  X,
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
  statusBadgeTone,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { API_BASE_URL, ApiError, apiRequest, getStoredToken } from "@/lib/api";
import { cn, formatDate, formatLabel } from "@/lib/utils";
import type { CandidateItem, JobItem, PaginatedResponse } from "@/types/api";

export default function CandidatesPage() {
  const { context } = useAuth();
  const isAdmin = context?.role === "owner" || context?.role === "admin";

  const [candidates, setCandidates] = useState<CandidateItem[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [mobileShowDetail, setMobileShowDetail] = useState(false);

  const [search, setSearch] = useState("");
  const [locationFilter, setLocationFilter] = useState("");
  const [skillFilter, setSkillFilter] = useState("");
  const [minExpFilter, setMinExpFilter] = useState("");
  const [consentOnly, setConsentOnly] = useState(false);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [showAdd, setShowAdd] = useState(false);
  const [exporting, setExporting] = useState(false);

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [location, setLocation] = useState("");
  const [currentTitle, setCurrentTitle] = useState("");
  const [experience, setExperience] = useState("");
  const [skillsText, setSkillsText] = useState("");
  const [jobId, setJobId] = useState("");
  const [consentGiven, setConsentGiven] = useState(true);
  const [saving, setSaving] = useState(false);

  const buildFilterQuery = useCallback(() => {
    const params = new URLSearchParams();
    if (search.trim()) params.set("search", search.trim());
    if (locationFilter.trim()) params.set("location", locationFilter.trim());
    if (skillFilter.trim()) params.set("skill", skillFilter.trim());
    if (minExpFilter.trim()) params.set("min_experience", minExpFilter.trim());
    if (consentOnly) params.set("consent_only", "true");
    return params;
  }, [search, locationFilter, skillFilter, minExpFilter, consentOnly]);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const params = buildFilterQuery();
      params.set("page_size", "50");
      const [candRes, jobRes] = await Promise.all([
        apiRequest<PaginatedResponse<CandidateItem>>(
          `/candidates?${params.toString()}`
        ),
        apiRequest<PaginatedResponse<JobItem>>("/jobs?page_size=100"),
      ]);
      setCandidates(candRes.items);
      setJobs(jobRes.items);
      setSelectedId((prev) =>
        prev && candRes.items.some((c) => c.id === prev)
          ? prev
          : candRes.items[0]?.id ?? null
      );
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load candidates."
      );
    } finally {
      setLoading(false);
    }
  }, [buildFilterQuery]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const selectedCandidate =
    candidates.find((c) => c.id === selectedId) ?? candidates[0] ?? null;

  const handleExportCsv = async () => {
    setExporting(true);
    setError(null);
    try {
      const params = buildFilterQuery();
      const token = getStoredToken();
      const res = await fetch(
        `${API_BASE_URL}/candidates/export?${params.toString()}`,
        {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        }
      );
      if (!res.ok) {
        throw new Error("CSV export requires Owner or Admin permissions.");
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "smarthire-candidates-export.csv";
      a.click();
      URL.revokeObjectURL(url);
      setFeedback(
        "Privacy-safe CSV downloaded (omits email/phone/resume text; audit logged)."
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "CSV export failed.");
    } finally {
      setExporting(false);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setFeedback(null);
    try {
      await apiRequest<CandidateItem>("/candidates", {
        method: "POST",
        body: {
          full_name: fullName,
          email,
          location: location || null,
          current_title: currentTitle || null,
          total_experience_years: experience ? Number(experience) : null,
          skills: skillsText
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
          job_id: jobId || null,
          consent_given: consentGiven,
          source: "manual",
        },
      });
      setFullName("");
      setEmail("");
      setLocation("");
      setCurrentTitle("");
      setExperience("");
      setSkillsText("");
      setJobId("");
      setShowAdd(false);
      setFeedback("Candidate added to workspace.");
      await loadData();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to add candidate."
      );
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (cand: CandidateItem) => {
    if (
      !window.confirm(
        `Permanently erase candidate "${cand.full_name}" and linked applications?`
      )
    ) {
      return;
    }
    try {
      await apiRequest(`/candidates/${cand.id}`, { method: "DELETE" });
      setFeedback("Candidate record erased.");
      setMobileShowDetail(false);
      await loadData();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to erase candidate."
      );
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Talent Directory
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            Candidates
          </h1>
          <p className="mt-1 text-sm text-ink-600">
            Master-detail directory. Filter by skill, location, experience, and
            recorded consent.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          {isAdmin && (
            <Button
              variant="secondary"
              loading={exporting}
              onClick={() => void handleExportCsv()}
            >
              <Download className="h-4 w-4" /> Export Privacy-Safe CSV
            </Button>
          )}
          <Button onClick={() => setShowAdd((v) => !v)}>
            {showAdd ? (
              <>
                <X className="h-4 w-4" /> Close
              </>
            ) : (
              <>
                <Plus className="h-4 w-4" /> Add Candidate
              </>
            )}
          </Button>
        </div>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {showAdd && (
        <Card variant="elevated" className="p-6">
          <h2 className="mb-4 text-base font-semibold text-ink-900">
            Add Candidate (Synthetic / Manual Entry)
          </h2>
          <form onSubmit={(e) => void handleCreate(e)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <Field label="Full name" required>
                <Input
                  required
                  placeholder="Rohan Kulkarni"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </Field>
              <Field label="Email" required>
                <Input
                  required
                  type="email"
                  placeholder="rohan@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </Field>
              <Field label="Current role title">
                <Input
                  placeholder="Backend Developer"
                  value={currentTitle}
                  onChange={(e) => setCurrentTitle(e.target.value)}
                />
              </Field>
              <Field label="Location">
                <Input
                  placeholder="Bengaluru"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </Field>
              <Field label="Total experience (years)">
                <Input
                  type="number"
                  step="0.5"
                  min={0}
                  max={60}
                  value={experience}
                  onChange={(e) => setExperience(e.target.value)}
                />
              </Field>
              <Field label="Assign to job (optional)">
                <Select
                  value={jobId}
                  onChange={(e) => setJobId(e.target.value)}
                >
                  <option value="">No job linked yet</option>
                  {jobs.map((job) => (
                    <option key={job.id} value={job.id}>
                      {job.title}
                    </option>
                  ))}
                </Select>
              </Field>
            </div>
            <Field label="Skills (comma-separated)">
              <Input
                placeholder="Python, FastAPI, PostgreSQL, Docker"
                value={skillsText}
                onChange={(e) => setSkillsText(e.target.value)}
              />
            </Field>
            <label className="flex items-center gap-2 text-sm text-ink-800">
              <input
                type="checkbox"
                checked={consentGiven}
                onChange={(e) => setConsentGiven(e.target.checked)}
                className="h-4 w-4 rounded border-border accent-forest"
              />
              Candidate notice / consent recorded for recruitment processing
            </label>
            <div className="flex justify-end">
              <Button type="submit" loading={saving}>
                Save Candidate
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Search & Filters */}
      <Card className="p-4">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <div className="relative lg:col-span-2">
            <Search className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-ink-400" />
            <Input
              className="pl-10"
              placeholder="Search name, email, role..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <Input
            placeholder="Filter location"
            value={locationFilter}
            onChange={(e) => setLocationFilter(e.target.value)}
          />
          <Input
            placeholder="Filter skill (e.g. Python)"
            value={skillFilter}
            onChange={(e) => setSkillFilter(e.target.value)}
          />
          <Input
            type="number"
            min={0}
            step="0.5"
            placeholder="Min years exp"
            value={minExpFilter}
            onChange={(e) => setMinExpFilter(e.target.value)}
          />
        </div>
        <label className="mt-3 flex items-center gap-2 text-xs text-ink-600">
          <input
            type="checkbox"
            checked={consentOnly}
            onChange={(e) => setConsentOnly(e.target.checked)}
            className="h-3.5 w-3.5 rounded border-border accent-forest"
          />
          Show only candidates with recorded consent
        </label>
      </Card>

      {loading ? (
        <PageLoader label="Loading candidates..." />
      ) : candidates.length === 0 ? (
        <EmptyState
          icon={<Users className="h-5 w-5" />}
          title="No candidates match"
          description="Adjust your filters or add a synthetic candidate record to test job assignments and pipeline stages."
          action={
            <Button onClick={() => setShowAdd(true)}>
              <Plus className="h-4 w-4" /> Add Candidate
            </Button>
          }
        />
      ) : (
        /* Master-Detail Split Layout */
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left: Candidate List */}
          <Card
            className={cn(
              "p-3 lg:col-span-5",
              mobileShowDetail ? "hidden lg:block" : "block"
            )}
          >
            <div className="mb-2 flex items-center justify-between px-2 py-1">
              <span className="text-xs font-bold uppercase tracking-wider text-ink-500">
                {candidates.length} Candidate
                {candidates.length === 1 ? "" : "s"}
              </span>
              <span className="text-[11px] text-ink-500">
                Select to inspect
              </span>
            </div>
            <div className="scrollbar-none max-h-[600px] space-y-2 overflow-y-auto p-1">
              {candidates.map((cand) => {
                const active = selectedCandidate?.id === cand.id;
                return (
                  <button
                    key={cand.id}
                    type="button"
                    onClick={() => {
                      setSelectedId(cand.id);
                      setMobileShowDetail(true);
                    }}
                    className={cn(
                      "w-full rounded-input p-3.5 text-left transition-all duration-150",
                      active
                        ? "nm-inset ring-1 ring-forest/35"
                        : "nm-raised-sm hover:bg-hover-surface"
                    )}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="truncate text-sm font-semibold text-ink-900">
                          {cand.full_name}
                        </p>
                        <p className="truncate text-xs text-ink-500">
                          {cand.current_title ?? "Role unspecified"}
                        </p>
                      </div>
                      <span className="shrink-0 text-[11px] font-medium text-ink-500">
                        {cand.total_experience_years != null
                          ? `${cand.total_experience_years}y`
                          : "—"}
                      </span>
                    </div>
                    <div className="mt-2 flex flex-wrap items-center gap-1.5">
                      {cand.location && (
                        <span className="text-[11px] text-ink-500">
                          {cand.location}
                        </span>
                      )}
                      {cand.applications[0] && (
                        <Badge tone={statusBadgeTone(cand.applications[0].stage)}>
                          {formatLabel(cand.applications[0].stage)}
                        </Badge>
                      )}
                    </div>
                  </button>
                );
              })}
            </div>
          </Card>

          {/* Right: Selected Candidate Profile Detail */}
          <Card
            variant="elevated"
            className={cn(
              "p-6 lg:col-span-7",
              mobileShowDetail ? "block" : "hidden lg:block"
            )}
          >
            {selectedCandidate ? (
              <div className="space-y-6">
                <button
                  type="button"
                  onClick={() => setMobileShowDetail(false)}
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-forest lg:hidden"
                >
                  <ArrowLeft className="h-3.5 w-3.5" /> Back to candidate list
                </button>

                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-border pb-5">
                  <div className="flex items-center gap-3.5">
                    <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-forest text-sm font-bold text-ivory dark:bg-brand-600 dark:text-evergreen">
                      {selectedCandidate.full_name
                        .split(" ")
                        .slice(0, 2)
                        .map((p) => p[0]?.toUpperCase() ?? "")
                        .join("") || "C"}
                    </span>
                    <div>
                      <h2 className="text-xl font-bold text-ink-900">
                        {selectedCandidate.full_name}
                      </h2>
                      <p className="text-sm text-ink-600">
                        {selectedCandidate.current_title ?? "Title not listed"}
                      </p>
                    </div>
                  </div>
                  {isAdmin && (
                    <Button
                      variant="ghost"
                      size="sm"
                      aria-label={`Erase ${selectedCandidate.full_name}`}
                      onClick={() => void handleDelete(selectedCandidate)}
                      className="text-semantic-error hover:bg-semantic-error/10"
                    >
                      <Trash2 className="h-4 w-4" /> Erase
                    </Button>
                  )}
                </div>

                {/* Metadata Grid */}
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="nm-inset flex items-center gap-2.5 rounded-input p-3 text-xs">
                    <Mail className="h-4 w-4 shrink-0 text-forest dark:text-sage" />
                    <span className="truncate font-medium text-ink-800">
                      {selectedCandidate.email}
                    </span>
                  </div>
                  <div className="nm-inset flex items-center gap-2.5 rounded-input p-3 text-xs">
                    <MapPin className="h-4 w-4 shrink-0 text-forest dark:text-sage" />
                    <span className="truncate font-medium text-ink-800">
                      {selectedCandidate.location ?? "Location unknown"}
                    </span>
                  </div>
                  <div className="nm-inset flex items-center gap-2.5 rounded-input p-3 text-xs">
                    <Briefcase className="h-4 w-4 shrink-0 text-forest dark:text-sage" />
                    <span className="font-medium text-ink-800">
                      {selectedCandidate.total_experience_years != null
                        ? `${selectedCandidate.total_experience_years} years experience`
                        : "Experience unknown"}
                    </span>
                  </div>
                  <div className="nm-inset flex items-center gap-2.5 rounded-input p-3 text-xs">
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-semantic-success" />
                    <span className="font-medium text-ink-800">
                      Consent:{" "}
                      {selectedCandidate.consent_given
                        ? "Recorded"
                        : "Pending / Not recorded"}
                    </span>
                  </div>
                </div>

                {/* Skills */}
                <div>
                  <h3 className="mb-2.5 text-xs font-bold uppercase tracking-wider text-ink-500">
                    Skills &amp; Technologies
                  </h3>
                  {selectedCandidate.skills.length === 0 ? (
                    <p className="text-xs text-ink-500">
                      No skills listed yet. Parse a resume in Resume
                      Intelligence to extract structured skills.
                    </p>
                  ) : (
                    <div className="flex flex-wrap gap-2">
                      {selectedCandidate.skills.map((skill) => (
                        <Badge key={skill} tone="purple">
                          {skill}
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>

                {/* Applications */}
                <div>
                  <h3 className="mb-2.5 text-xs font-bold uppercase tracking-wider text-ink-500">
                    Linked Applications ({selectedCandidate.applications.length})
                  </h3>
                  {selectedCandidate.applications.length === 0 ? (
                    <div className="nm-inset rounded-input p-4 text-xs text-ink-500">
                      Not linked to any job opening yet.
                    </div>
                  ) : (
                    <div className="space-y-2.5">
                      {selectedCandidate.applications.map((app) => (
                        <div
                          key={app.id}
                          className="nm-raised-sm flex flex-wrap items-center justify-between gap-2 rounded-input px-4 py-3"
                        >
                          <div className="min-w-0">
                            <p className="truncate text-sm font-semibold text-ink-900">
                              {app.job_title}
                            </p>
                            <p className="text-xs text-ink-500">
                              Added {formatDate(selectedCandidate.created_at)}
                            </p>
                          </div>
                          <Badge tone={statusBadgeTone(app.stage)}>
                            {formatLabel(app.stage)}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <p className="py-12 text-center text-sm text-ink-500">
                Select a candidate from the list to view full details.
              </p>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}
