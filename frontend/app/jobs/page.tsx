"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Briefcase, MapPin, Search } from "lucide-react";

import { BrandLogo } from "@/components/ui/brand-logo";
import {
  Alert,
  Badge,
  Card,
  EmptyState,
  Input,
  PageLoader,
} from "@/components/ui/primitives";
import { apiRequest } from "@/lib/api";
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
  experience_min_years: number | null;
  experience_max_years: number | null;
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

  return (
    <div className="min-h-screen bg-ink-50">
      <header className="border-b border-ink-200 bg-white">
        <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-6">
          <Link href="/">
            <BrandLogo variant="light" />
          </Link>
          <div className="flex items-center gap-3 text-sm font-medium">
            <Link href="/login" className="text-ink-600 hover:text-ink-900">
              Recruiter Sign in
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6 py-10">
        <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-ink-900">
              Open Positions
            </h1>
            <p className="mt-1 text-sm text-ink-600">
              Published roles across organizations using SmartHire.
            </p>
          </div>
          <div className="relative w-full sm:w-72">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-ink-400" />
            <Input
              placeholder="Search title or location..."
              className="pl-9"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
        </div>

        {error && (
          <div className="mb-6">
            <Alert tone="error" message={error} />
          </div>
        )}

        {loading ? (
          <PageLoader label="Loading open roles..." />
        ) : jobs.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="h-5 w-5" />}
            title="No published openings found"
            description="Check back soon or ask your recruiter to publish a role from the HireFlow workspace."
          />
        ) : (
          <div className="space-y-4">
            {jobs.map((job) => (
              <Card key={job.id} className="p-6">
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <p className="text-xs font-medium text-brand-700">
                      {job.organization_name}
                    </p>
                    <h2 className="mt-0.5 text-lg font-semibold text-ink-900">
                      {job.title}
                    </h2>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-ink-600">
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
                  <Badge tone="green">Published</Badge>
                </div>
                {job.description && (
                  <p className="mt-4 line-clamp-2 text-sm text-ink-600">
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
                <p className="mt-4 text-xs text-ink-500">
                  Public candidate application form with resume upload and
                  consent capture arrives in Phase 2.
                </p>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
