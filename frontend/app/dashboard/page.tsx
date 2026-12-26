"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  Briefcase,
  CheckCircle2,
  Cpu,
  KanbanSquare,
  Users,
} from "lucide-react";

import {
  Alert,
  Badge,
  Card,
  PageLoader,
  statusBadgeTone,
} from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type { AnalyticsOverview } from "@/types/api";

export default function DashboardOverviewPage() {
  const { context } = useAuth();
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    apiRequest<AnalyticsOverview>("/analytics/overview")
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err: unknown) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Failed to load dashboard overview."
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) return <PageLoader label="Loading recruitment overview..." />;

  if (error || !data) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold text-ink-900">Overview</h1>
        <Alert
          tone="error"
          message={error ?? "Overview metrics are unavailable for your role."}
        />
      </div>
    );
  }

  const maxStage = Math.max(1, ...data.stage_breakdown.map((s) => s.count));

  const kpis = [
    {
      label: "Active Jobs",
      value: data.active_jobs,
      sub: `${data.total_jobs} total (${data.draft_jobs} draft)`,
      icon: Briefcase,
      href: "/dashboard/jobs",
    },
    {
      label: "Candidates",
      value: data.total_candidates,
      sub: "In your organization workspace",
      icon: Users,
      href: "/dashboard/candidates",
    },
    {
      label: "Applications",
      value: data.total_applications,
      sub: `${data.interviews_stage_count} currently in interview`,
      icon: KanbanSquare,
      href: "/dashboard/applications",
    },
    {
      label: "Selected (Human)",
      value: data.selected_count,
      sub: "Recorded by recruiters",
      icon: CheckCircle2,
      href: "/dashboard/applications",
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-ink-900">
            Welcome back, {context?.user.full_name.split(" ")[0]}
          </h1>
          <p className="mt-0.5 text-sm text-ink-500">
            Organization-scoped recruitment summary for{" "}
            {context?.organization.name}.
          </p>
        </div>
        <div className="inline-flex items-center gap-2 rounded-lg border border-ink-200 bg-white px-3 py-1.5 text-xs font-medium text-ink-700">
          <Cpu className="h-3.5 w-3.5 text-brand-600" />
          AI Engine: <span className="uppercase">{data.ai_provider_mode}</span>{" "}
          (₹0 mode)
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <Link key={kpi.label} href={kpi.href}>
              <Card className="p-5 transition-colors hover:border-brand-300">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-ink-500">
                    {kpi.label}
                  </span>
                  <Icon className="h-4 w-4 text-ink-400" />
                </div>
                <p className="mt-2 text-3xl font-bold text-ink-900">
                  {kpi.value}
                </p>
                <p className="mt-1 text-xs text-ink-500">{kpi.sub}</p>
              </Card>
            </Link>
          );
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        <Card className="p-6 lg:col-span-3">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-ink-900">
              Pipeline Stage Breakdown
            </h2>
            <Link
              href="/dashboard/applications"
              className="text-xs font-medium text-brand-600 hover:text-brand-700"
            >
              Manage Pipeline →
            </Link>
          </div>
          <div className="space-y-3">
            {data.stage_breakdown.map((row) => (
              <div key={row.stage} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium text-ink-700">
                    {formatLabel(row.stage)}
                  </span>
                  <span className="font-semibold text-ink-900">
                    {row.count}
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-ink-100">
                  <div
                    className="h-full rounded-full bg-brand-600 transition-all"
                    style={{
                      width: `${Math.round((row.count / maxStage) * 100)}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-6 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-ink-900">Top Jobs</h2>
            <Link
              href="/dashboard/jobs"
              className="text-xs font-medium text-brand-600 hover:text-brand-700"
            >
              View all →
            </Link>
          </div>
          {data.top_jobs.length === 0 ? (
            <p className="text-sm text-ink-500">
              No jobs created yet. Publish your first role to start receiving
              applications.
            </p>
          ) : (
            <ul className="divide-y divide-ink-100">
              {data.top_jobs.map((job) => (
                <li
                  key={job.job_id}
                  className="flex items-center justify-between gap-3 py-2.5"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-ink-900">
                      {job.title}
                    </p>
                    <p className="text-xs text-ink-500">
                      {job.department ?? "General"} · {job.application_count}{" "}
                      applicant{job.application_count === 1 ? "" : "s"}
                    </p>
                  </div>
                  <Badge tone={statusBadgeTone(job.status)}>
                    {formatLabel(job.status)}
                  </Badge>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>

      <Card className="p-6">
        <div className="mb-4 flex items-center gap-2">
          <Activity className="h-4 w-4 text-ink-500" />
          <h2 className="text-sm font-semibold text-ink-900">
            Recent Audit Activity
          </h2>
        </div>
        {data.recent_activity.length === 0 ? (
          <p className="text-sm text-ink-500">No recorded events yet.</p>
        ) : (
          <ul className="divide-y divide-ink-100">
            {data.recent_activity.map((event) => (
              <li
                key={event.id}
                className="flex flex-col gap-1 py-2.5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="text-sm text-ink-700">
                  <span className="font-medium text-ink-900">
                    {formatLabel(event.action)}
                  </span>{" "}
                  <span className="text-ink-500">
                    ({formatLabel(event.entity_type)})
                  </span>
                </div>
                <span className="text-xs text-ink-500">
                  {formatDate(event.created_at)}
                </span>
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
