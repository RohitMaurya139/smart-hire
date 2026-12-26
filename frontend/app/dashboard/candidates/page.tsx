"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Plus, Search, Trash2, Users, X } from "lucide-react";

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
import { ApiError, apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type { CandidateItem, JobItem, PaginatedResponse } from "@/types/api";

export default function CandidatesPage() {
  const { context } = useAuth();
  const canDelete = context?.role === "owner" || context?.role === "admin";

  const [candidates, setCandidates] = useState<CandidateItem[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [showAdd, setShowAdd] = useState(false);

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [location, setLocation] = useState("");
  const [currentTitle, setCurrentTitle] = useState("");
  const [experience, setExperience] = useState("");
  const [skillsText, setSkillsText] = useState("");
  const [jobId, setJobId] = useState("");
  const [consentGiven, setConsentGiven] = useState(true);
  const [saving, setSaving] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const q = search.trim()
        ? `?search=${encodeURIComponent(search.trim())}&page_size=50`
        : "?page_size=50";
      const [candRes, jobRes] = await Promise.all([
        apiRequest<PaginatedResponse<CandidateItem>>(`/candidates${q}`),
        apiRequest<PaginatedResponse<JobItem>>("/jobs?page_size=100"),
      ]);
      setCandidates(candRes.items);
      setJobs(jobRes.items);
      setError(null);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load candidates."
      );
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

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
      await loadData();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to erase candidate."
      );
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-ink-900">
            Candidates
          </h1>
          <p className="mt-0.5 text-sm text-ink-500">
            Organization-scoped candidate directory. Use synthetic profiles for
            development.
          </p>
        </div>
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

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {showAdd && (
        <Card className="p-6">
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
                  placeholder="rohan@example.invalid"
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
            <Field
              label="Skills (comma-separated)"
              hint="Resume PDF/DOCX auto-extraction arrives in Phase 2."
            >
              <Input
                placeholder="Python, FastAPI, PostgreSQL, Docker"
                value={skillsText}
                onChange={(e) => setSkillsText(e.target.value)}
              />
            </Field>
            <label className="flex items-center gap-2 text-sm text-ink-700">
              <input
                type="checkbox"
                checked={consentGiven}
                onChange={(e) => setConsentGiven(e.target.checked)}
                className="h-4 w-4 rounded border-ink-300 text-brand-600"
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

      <div className="relative max-w-md">
        <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-ink-400" />
        <Input
          className="pl-9"
          placeholder="Search name, email, role, or location..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {loading ? (
        <PageLoader label="Loading candidates..." />
      ) : candidates.length === 0 ? (
        <EmptyState
          icon={<Users className="h-5 w-5" />}
          title="No candidates yet"
          description="Add a synthetic candidate record to test job assignments and pipeline stages."
          action={
            <Button onClick={() => setShowAdd(true)}>
              <Plus className="h-4 w-4" /> Add Candidate
            </Button>
          }
        />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-ink-200 bg-ink-50 text-xs font-semibold uppercase tracking-wide text-ink-500">
                <tr>
                  <th className="px-4 py-3">Candidate</th>
                  <th className="px-4 py-3">Title &amp; Exp</th>
                  <th className="px-4 py-3">Skills</th>
                  <th className="px-4 py-3">Applications</th>
                  <th className="px-4 py-3">Added</th>
                  {canDelete && <th className="px-4 py-3 text-right">Actions</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-ink-100">
                {candidates.map((cand) => (
                  <tr key={cand.id} className="hover:bg-ink-50/70">
                    <td className="px-4 py-3">
                      <p className="font-medium text-ink-900">
                        {cand.full_name}
                      </p>
                      <p className="text-xs text-ink-500">{cand.email}</p>
                    </td>
                    <td className="px-4 py-3 text-xs text-ink-700">
                      <p>{cand.current_title ?? "—"}</p>
                      <p className="text-ink-500">
                        {cand.total_experience_years != null
                          ? `${cand.total_experience_years} yrs`
                          : "Exp unknown"}{" "}
                        · {cand.location ?? "Location unknown"}
                      </p>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex max-w-xs flex-wrap gap-1">
                        {cand.skills.length === 0 ? (
                          <span className="text-xs text-ink-400">
                            Not listed
                          </span>
                        ) : (
                          cand.skills.slice(0, 4).map((skill) => (
                            <Badge key={skill} tone="neutral">
                              {skill}
                            </Badge>
                          ))
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      {cand.applications.length === 0 ? (
                        <span className="text-xs text-ink-400">Unassigned</span>
                      ) : (
                        <div className="space-y-1">
                          {cand.applications.map((app) => (
                            <div
                              key={app.id}
                              className="flex items-center gap-1.5 text-xs"
                            >
                              <Badge tone={statusBadgeTone(app.stage)}>
                                {formatLabel(app.stage)}
                              </Badge>
                              <span className="truncate text-ink-600">
                                {app.job_title}
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </td>
                    <td className="px-4 py-3 text-xs text-ink-500">
                      {formatDate(cand.created_at)}
                    </td>
                    {canDelete && (
                      <td className="px-4 py-3 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          aria-label={`Erase ${cand.full_name}`}
                          onClick={() => void handleDelete(cand)}
                        >
                          <Trash2 className="h-4 w-4 text-ink-500 hover:text-red-600" />
                        </Button>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
}
