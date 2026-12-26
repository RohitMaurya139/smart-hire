"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Briefcase, MapPin, Search, X } from "lucide-react";

import { BrandLogo } from "@/components/ui/brand-logo";
import {
  Alert,
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  PageLoader,
  Textarea,
} from "@/components/ui/primitives";
import { ApiError, apiFormRequest, apiRequest } from "@/lib/api";
import { formatCurrencyRange, formatLabel } from "@/lib/utils";
import type { PaginatedResponse } from "@/types/api";

interface PublicJobItem {
  id: string;
  organization_name: string;
  title: string;
  department: string | null;
  location: string | null;
  work_mode: string;
  employment_type: string;
  salary_min: number | null;
  salary_max: number | null;
  currency: string;
  description: string;
  requirements: Array<{ id?: string; label: string; importance: string }>;
}

export default function PublicJobsPage() {
  const [jobs, setJobs] = useState<PublicJobItem[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Apply panel state
  const [applyingJob, setApplyingJob] = useState<PublicJobItem | null>(null);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [location, setLocation] = useState("");
  const [coverNote, setCoverNote] = useState("");
  const [consentGiven, setConsentGiven] = useState(false);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [applyError, setApplyError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    const q = search.trim() ? `?search=${encodeURIComponent(search.trim())}` : "";
    apiRequest<PaginatedResponse<PublicJobItem>>(`/public/jobs${q}`, {
      auth: false,
    })
      .then((res) => {
        if (active) {
          setJobs(res.items);
          setError(null);
        }
      })
      .catch((err: unknown) => {
        if (active) {
          setError(
            err instanceof Error ? err.message : "Failed to load open jobs."
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [search]);

  const handleApplySubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!applyingJob || !resumeFile) {
      setApplyError("Please attach a PDF or DOCX resume.");
      return;
    }
    if (!consentGiven) {
      setApplyError("Please confirm consent to process your application.");
      return;
    }
    setSubmitting(true);
    setApplyError(null);
    try {
      const fd = new FormData();
      fd.append("full_name", fullName);
      fd.append("email", email);
      if (phone) fd.append("phone", phone);
      if (location) fd.append("location", location);
      if (coverNote) fd.append("cover_note", coverNote);
      fd.append("consent_given", "true");
      fd.append("resume", resumeFile);

      await apiFormRequest(`/public/jobs/${applyingJob.id}/apply`, fd, {
        auth: false,
      });
      setSuccessMsg(
        `Application submitted for ${applyingJob.title}. Thank you!`
      );
      setApplyingJob(null);
      setFullName("");
      setEmail("");
      setPhone("");
      setLocation("");
      setCoverNote("");
      setConsentGiven(false);
      setResumeFile(null);
    } catch (err) {
      setApplyError(
        err instanceof ApiError ? err.message : "Unable to submit application."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F1E8]">
      <header className="border-b border-[#E1E6DF] bg-white">
        <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-6">
          <Link href="/" className="shrink-0">
            <BrandLogo variant="lockup" size="sm" />
          </Link>
          <div className="flex items-center gap-3 text-sm font-medium">
            <Link href="/login" className="text-[#63716A] hover:text-[#172923]">
              Recruiter Sign in
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-10">
        <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-[#102B25]">
              Open Positions
            </h1>
            <p className="mt-1 text-sm text-[#63716A]">
              Published roles across organizations using SmartHire.
            </p>
          </div>
          <div className="relative w-full sm:w-72">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[#89948D]" />
            <Input
              placeholder="Search title or location..."
              className="pl-9"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        {successMsg && (
          <div className="mb-6">
            <Alert tone="success" message={successMsg} />
          </div>
        )}
        {error && (
          <div className="mb-6">
            <Alert tone="error" message={error} />
          </div>
        )}

        {applyingJob && (
          <Card className="mb-8 p-6">
            <div className="mb-4 flex items-center justify-between border-b border-[#E1E6DF] pb-3">
              <div>
                <h2 className="text-base font-semibold text-[#172923]">
                  Apply for {applyingJob.title}
                </h2>
                <p className="text-xs text-[#63716A]">
                  {applyingJob.organization_name}
                </p>
              </div>
              <button
                type="button"
                aria-label="Close application form"
                onClick={() => setApplyingJob(null)}
                className="rounded-lg p-1.5 text-[#63716A] hover:bg-[#EDF2EC]"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <form
              onSubmit={(e) => void handleApplySubmit(e)}
              className="space-y-4"
            >
              {applyError && <Alert tone="error" message={applyError} />}
              <div className="grid gap-4 sm:grid-cols-2">
                <Field label="Full name" required>
                  <Input
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                  />
                </Field>
                <Field label="Email" required>
                  <Input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                  />
                </Field>
                <Field label="Phone (optional)">
                  <Input
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </Field>
                <Field label="Location (optional)">
                  <Input
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                  />
                </Field>
              </div>
              <Field label="Resume (PDF or DOCX, max 5 MB)" required>
                <input
                  type="file"
                  required
                  accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                  onChange={(e) => setResumeFile(e.target.files?.[0] ?? null)}
                  className="block w-full rounded-lg border border-[#E1E6DF] bg-white px-3 py-1.5 text-xs file:mr-3 file:rounded file:border-0 file:bg-[#EAF0E9] file:px-3 file:py-1 file:font-medium file:text-[#173B32]"
                />
              </Field>
              <Field label="Cover note (optional)">
                <Textarea
                  rows={2}
                  value={coverNote}
                  onChange={(e) => setCoverNote(e.target.value)}
                />
              </Field>
              <label className="flex items-start gap-2 text-xs text-[#63716A]">
                <input
                  type="checkbox"
                  checked={consentGiven}
                  onChange={(e) => setConsentGiven(e.target.checked)}
                  className="mt-0.5 h-4 w-4 rounded border-[#E1E6DF] text-[#173B32]"
                />
                <span>
                  I consent to the hiring organization storing and reviewing my
                  application and resume for recruitment purposes. All hiring
                  decisions are reviewed by humans.
                </span>
              </label>
              <div className="flex justify-end gap-2">
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setApplyingJob(null)}
                >
                  Cancel
                </Button>
                <Button type="submit" loading={submitting}>
                  Submit Application
                </Button>
              </div>
            </form>
          </Card>
        )}

        {loading ? (
          <PageLoader label="Loading open roles..." />
        ) : jobs.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="h-5 w-5" />}
            title="No published openings found"
            description="Check back soon or ask your recruiter to publish a role from the SmartHire workspace."
          />
        ) : (
          <div className="space-y-4">
            {jobs.map((job) => (
              <Card key={job.id} className="p-6">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <p className="text-xs font-medium text-[#173B32]">
                      {job.organization_name}
                    </p>
                    <h2 className="mt-0.5 text-lg font-semibold text-[#172923]">
                      {job.title}
                    </h2>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-[#63716A]">
                      {job.location && (
                        <span className="inline-flex items-center gap-1">
                          <MapPin className="h-3.5 w-3.5" />
                          {job.location}
                        </span>
                      )}
                      <Badge tone="neutral">{formatLabel(job.work_mode)}</Badge>
                      <Badge tone="neutral">
                        {formatLabel(job.employment_type)}
                      </Badge>
                      <span>
                        {formatCurrencyRange(
                          job.salary_min,
                          job.salary_max,
                          job.currency
                        )}
                      </span>
                    </div>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <Badge tone="green">Published</Badge>
                    <Button
                      size="sm"
                      onClick={() => {
                        setApplyingJob(job);
                        setApplyError(null);
                        setSuccessMsg(null);
                      }}
                    >
                      Apply Now
                    </Button>
                  </div>
                </div>
                {job.description && (
                  <p className="mt-4 line-clamp-2 text-sm text-[#63716A]">
                    {job.description}
                  </p>
                )}
                {job.requirements.length > 0 && (
                  <div className="mt-4 flex flex-wrap gap-1.5">
                    {job.requirements.slice(0, 5).map((req, idx) => (
                      <Badge
                        key={req.id ?? idx}
                        tone={req.importance === "required" ? "blue" : "neutral"}
                      >
                        {req.label}
                      </Badge>
                    ))}
                  </div>
                )}
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
