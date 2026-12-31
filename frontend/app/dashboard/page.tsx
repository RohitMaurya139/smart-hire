"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  ArrowRight,
  Briefcase,
  CheckCircle2,
  Cpu,
  KanbanSquare,
  ShieldCheck,
  Sparkles,
  Users,
} from "lucide-react";

import {
  StaggerContainer,
  StaggerItem,
} from "@/components/motion/motion-primitives";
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
        <h1 className="text-3xl font-bold tracking-tight text-ink-900">
          Overview
        </h1>
        <Alert
          tone="error"
          message={error ?? "Overview metrics are unavailable for your role."}
        />
      </div>
    );
  }

  const maxStage = Math.max(1, ...data.stage_breakdown.map((s) => s.count));
  const isMock = data.ai_provider_mode.toLowerCase() === "mock";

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
      {/* Greeting Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Recruitment Workspace
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            Welcome back, {context?.user.full_name.split(" ")[0]}
          </h1>
          <p className="mt-1 text-sm text-ink-600">
            Organization-scoped recruitment summary for{" "}
            <span className="font-semibold text-ink-900">
              {context?.organization.name}
            </span>
            .
          </p>
        </div>

        <div className="nm-raised-sm inline-flex items-center gap-2 self-start rounded-full px-3.5 py-1.5 text-xs font-semibold text-ink-800 sm:self-auto">
          <Cpu className="h-3.5 w-3.5 text-forest dark:text-sage" />
          <span>
            AI Engine:{" "}
            <span className="uppercase">{data.ai_provider_mode}</span>
            {isMock ? " (₹0 mode)" : " (live)"}
          </span>
        </div>
      </div>

      {/* Bento KPI Row */}
      <StaggerContainer className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <StaggerItem key={kpi.label}>
              <Link href={kpi.href} className="group block h-full">
                <Card variant="kpi" className="h-full p-6">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold uppercase tracking-wide text-ink-500">
                      {kpi.label}
                    </span>
                    <span className="nm-inset flex h-9 w-9 items-center justify-center rounded-icon text-forest transition-transform duration-150 group-hover:scale-105 dark:text-sage">
                      <Icon className="h-4 w-4" />
                    </span>
                  </div>
                  <p className="mt-4 text-3xl font-bold tabular-nums tracking-tight text-ink-900">
                    {kpi.value}
                  </p>
                  <p className="mt-1.5 text-xs text-ink-500">{kpi.sub}</p>
                </Card>
              </Link>
            </StaggerItem>
          );
        })}
      </StaggerContainer>

      {/* Asymmetric Bento Grid */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="p-6 lg:col-span-7">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-ink-900">
                Pipeline Stage Breakdown
              </h2>
              <p className="mt-0.5 text-xs text-ink-500">
                Live distribution across active recruitment stages
              </p>
            </div>
            <Link
              href="/dashboard/applications"
              className="inline-flex items-center gap-1 text-xs font-semibold text-forest hover:text-evergreen dark:text-sage dark:hover:text-ivory"
            >
              Manage Pipeline <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          <div className="space-y-4">
            {data.stage_breakdown.map((row) => {
              const pct = Math.round((row.count / maxStage) * 100);
              return (
                <div key={row.stage} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-semibold text-ink-800">
                      {formatLabel(row.stage)}
                    </span>
                    <span className="font-bold tabular-nums text-ink-900">
                      {row.count}
                    </span>
                  </div>
                  <div className="nm-inset h-2.5 w-full overflow-hidden rounded-full p-0.5">
                    <div
                      className="h-full rounded-full bg-forest transition-all duration-300 dark:bg-brand-600"
                      style={{ width: `${Math.max(row.count > 0 ? 4 : 0, pct)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>

        <Card className="flex flex-col p-6 lg:col-span-5">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-ink-900">Top Jobs</h2>
              <p className="mt-0.5 text-xs text-ink-500">
                Highest application activity
              </p>
            </div>
            <Link
              href="/dashboard/jobs"
              className="inline-flex items-center gap-1 text-xs font-semibold text-forest hover:text-evergreen dark:text-sage dark:hover:text-ivory"
            >
              View all <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
          {data.top_jobs.length === 0 ? (
            <div className="nm-inset flex flex-1 items-center justify-center rounded-card p-6 text-center text-sm text-ink-500">
              No jobs created yet. Publish your first role to start receiving
              applications.
            </div>
          ) : (
            <ul className="space-y-2.5">
              {data.top_jobs.map((job) => (
                <li
                  key={job.job_id}
                  className="nm-raised-sm flex items-center justify-between gap-3 rounded-input px-4 py-3"
                >
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-ink-900">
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

      {/* Bottom Bento Row: Audit Activity + AI Workspace Shortcuts */}
      <div className="grid gap-6 lg:grid-cols-12">
        <Card className="p-6 lg:col-span-8">
          <div className="mb-4 flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
                <Activity className="h-4 w-4" />
              </span>
              <h2 className="text-base font-semibold text-ink-900">
                Recent Audit Activity
              </h2>
            </div>
            <Link
              href="/dashboard/analytics"
              className="text-xs font-semibold text-forest hover:text-evergreen dark:text-sage dark:hover:text-ivory"
            >
              Full timeline →
            </Link>
          </div>
          {data.recent_activity.length === 0 ? (
            <p className="text-sm text-ink-500">No recorded events yet.</p>
          ) : (
            <ul className="divide-y divide-border/70">
              {data.recent_activity.map((event) => (
                <li
                  key={event.id}
                  className="flex flex-col gap-1 py-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="text-sm text-ink-700">
                    <span className="font-semibold text-ink-900">
                      {formatLabel(event.action)}
                    </span>{" "}
                    <span className="text-ink-500">
                      ({formatLabel(event.entity_type)})
                    </span>
                  </div>
                  <span className="text-xs font-medium text-ink-500">
                    {formatDate(event.created_at)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card variant="ai" className="flex flex-col justify-between p-6 lg:col-span-4">
          <div>
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.12em] text-forest dark:text-sage">
              <Sparkles className="h-3.5 w-3.5 text-brass" />
              Human-Led AI Tools
            </div>
            <h2 className="mt-2 text-base font-semibold text-ink-900">
              Speed up screening without losing control
            </h2>
            <p className="mt-2 text-xs leading-relaxed text-ink-600">
              Upload batches in Resume Intelligence, chat with the tenant-scoped
              LangGraph assistant, or review draft emails before sending.
            </p>

            <div className="mt-4 space-y-2">
              <Link
                href="/dashboard/resumes"
                className="nm-raised-sm nm-pressed flex items-center justify-between rounded-btn px-3.5 py-2.5 text-xs font-semibold text-ink-900 hover:bg-hover-surface"
              >
                <span>Resume Intelligence</span>
                <ArrowRight className="h-3.5 w-3.5 text-forest dark:text-sage" />
              </Link>
              <Link
                href="/dashboard/assistant"
                className="nm-raised-sm nm-pressed flex items-center justify-between rounded-btn px-3.5 py-2.5 text-xs font-semibold text-ink-900 hover:bg-hover-surface"
              >
                <span>AI Recruiter Assistant</span>
                <ArrowRight className="h-3.5 w-3.5 text-forest dark:text-sage" />
              </Link>
            </div>
          </div>

          <div className="mt-5 flex items-center gap-2 border-t border-border/70 pt-4 text-[11px] text-ink-500">
            <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-semantic-success" />
            <span>Protected traits excluded · Every stage change audited</span>
          </div>
        </Card>
      </div>
    </div>
  );
}
