"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Activity, BarChart3, Cpu } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useTheme } from "@/components/theme/theme-provider";
import {
  Alert,
  Badge,
  Button,
  Card,
  PageLoader,
  Select,
} from "@/components/ui/primitives";
import { apiRequest } from "@/lib/api";
import { formatDate, formatLabel } from "@/lib/utils";
import type {
  ActivityLogItem,
  AnalyticsOverview,
  DetailedAnalytics,
  PaginatedResponse,
} from "@/types/api";

const ENTITY_TYPES = [
  "",
  "job",
  "candidate",
  "application",
  "interview",
  "communication",
  "onboarding",
  "organization_member",
  "invitation",
  "assistant",
];

export default function AnalyticsPage() {
  const { theme } = useTheme();
  const isDark = theme === "dark";

  const chartGrid = isDark ? "#384D42" : "#D5DED4";
  const chartTick = isDark ? "#C0CCC2" : "#52635A";
  const chartPrimary = isDark ? "#6D9C82" : "#173B32";
  const tooltipStyle = {
    backgroundColor: isDark ? "#293A32" : "#F5F8F4",
    border: `1px solid ${isDark ? "#384D42" : "#D5DED4"}`,
    borderRadius: "12px",
    color: isDark ? "#F5F1E8" : "#172923",
    fontSize: "12px",
  };

  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [detailed, setDetailed] = useState<DetailedAnalytics | null>(null);
  const [days, setDays] = useState("14");
  const [logs, setLogs] = useState<PaginatedResponse<ActivityLogItem> | null>(
    null
  );
  const [entityFilter, setEntityFilter] = useState("");
  const [page, setPage] = useState(1);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadAnalytics = useCallback(async () => {
    try {
      const [ov, det] = await Promise.all([
        apiRequest<AnalyticsOverview>("/analytics/overview"),
        apiRequest<DetailedAnalytics>(`/analytics/detailed?days=${days}`),
      ]);
      setOverview(ov);
      setDetailed(det);
      setError(null);
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Failed to load analytics."
      );
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    void loadAnalytics();
  }, [loadAnalytics]);

  const loadLogs = useCallback(async () => {
    try {
      const params = new URLSearchParams({
        page: String(page),
        page_size: "12",
      });
      if (entityFilter) params.set("entity_type", entityFilter);
      const res = await apiRequest<PaginatedResponse<ActivityLogItem>>(
        `/audit/logs?${params.toString()}`
      );
      setLogs(res);
    } catch {
      setLogs(null);
    }
  }, [entityFilter, page]);

  useEffect(() => {
    void loadLogs();
  }, [loadLogs]);

  if (loading) return <PageLoader label="Computing metrics..." />;
  if (error || !overview || !detailed) {
    return <Alert tone="error" message={error ?? "Analytics unavailable."} />;
  }

  const selectionRate =
    overview.total_applications > 0
      ? Math.round((overview.selected_count / overview.total_applications) * 100)
      : 0;

  const funnelChartData = detailed.funnel.map((s) => ({
    name: formatLabel(s.stage),
    count: s.count,
    conversion: s.conversion_pct,
    avgDays: s.avg_days_in_stage,
  }));

  const dateChartData = detailed.applications_by_date.map((d) => ({
    date: d.date.slice(5),
    count: d.count,
  }));

  const jobChartData = detailed.applications_by_job.slice(0, 6).map((j) => ({
    title: j.title.length > 22 ? `${j.title.slice(0, 20)}…` : j.title,
    applications: j.application_count,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Insights &amp; Audit
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            Analytics &amp; Activity Timeline
          </h1>
          <p className="mt-1 text-sm text-ink-600">
            Live pipeline metrics, AI usage metering, and append-only audit
            history for your organization.
          </p>
        </div>
        <Select
          aria-label="Analytics trend window"
          className="sm:w-44"
          value={days}
          onChange={(e) => setDays(e.target.value)}
        >
          <option value="14">Last 14 days</option>
          <option value="30">Last 30 days</option>
          <option value="60">Last 60 days</option>
        </Select>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <Card variant="kpi" className="p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-500">
            Total Applications
          </p>
          <p className="mt-3 text-3xl font-bold tabular-nums text-ink-900">
            {overview.total_applications}
          </p>
        </Card>
        <Card variant="kpi" className="p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-500">
            Active Openings
          </p>
          <p className="mt-3 text-3xl font-bold tabular-nums text-ink-900">
            {overview.active_jobs}
          </p>
        </Card>
        <Card variant="kpi" className="p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-500">
            Selection Rate
          </p>
          <p className="mt-3 text-3xl font-bold tabular-nums text-ink-900">
            {selectionRate}%
          </p>
        </Card>
        <Card variant="kpi" className="p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-ink-500">
            Avg Time to Hire
          </p>
          <p className="mt-3 text-3xl font-bold tabular-nums text-ink-900">
            {detailed.avg_time_to_hire_days != null
              ? `${detailed.avg_time_to_hire_days}d`
              : "—"}
          </p>
          <p className="mt-1 text-[11px] text-ink-500">
            {detailed.selected_count} selected candidate
            {detailed.selected_count === 1 ? "" : "s"}
          </p>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <div className="mb-4 flex items-center gap-2.5">
            <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
              <BarChart3 className="h-4 w-4" />
            </span>
            <h2 className="text-base font-semibold text-ink-900">
              Hiring Funnel Distribution
            </h2>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={funnelChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartGrid} />
                <XAxis
                  dataKey="name"
                  tick={{ fontSize: 11, fill: chartTick }}
                  axisLine={{ stroke: chartGrid }}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{ fontSize: 11, fill: chartTick }}
                  axisLine={{ stroke: chartGrid }}
                />
                <Tooltip contentStyle={tooltipStyle} />
                <Bar
                  dataKey="count"
                  fill={chartPrimary}
                  radius={[8, 8, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-base font-semibold text-ink-900">
              Applications Trend ({days}d)
            </h2>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dateChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={chartGrid} />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 11, fill: chartTick }}
                  axisLine={{ stroke: chartGrid }}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{ fontSize: 11, fill: chartTick }}
                  axisLine={{ stroke: chartGrid }}
                />
                <Tooltip contentStyle={tooltipStyle} />
                <Area
                  type="monotone"
                  dataKey="count"
                  stroke={chartPrimary}
                  fill="#A8B8A7"
                  fillOpacity={isDark ? 0.25 : 0.38}
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <h2 className="mb-4 text-base font-semibold text-ink-900">
            Applications by Job
          </h2>
          {jobChartData.length === 0 ? (
            <p className="py-12 text-center text-xs text-ink-500">
              No jobs recorded yet.
            </p>
          ) : (
            <div className="h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={jobChartData}
                  layout="vertical"
                  margin={{ left: 16 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke={chartGrid} />
                  <XAxis
                    type="number"
                    allowDecimals={false}
                    tick={{ fontSize: 11, fill: chartTick }}
                  />
                  <YAxis
                    type="category"
                    dataKey="title"
                    width={130}
                    tick={{ fontSize: 11, fill: chartTick }}
                  />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Bar
                    dataKey="applications"
                    fill="#B79A62"
                    radius={[0, 8, 8, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </Card>

        <Card variant="ai" className="space-y-4 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
                <Cpu className="h-4 w-4" />
              </span>
              <h2 className="text-base font-semibold text-ink-900">
                AI Usage Metering
              </h2>
            </div>
            <Badge tone="purple">{overview.ai_provider_mode}</Badge>
          </div>
          <div className="grid grid-cols-3 gap-3 text-center">
            <div className="nm-inset rounded-input p-3.5">
              <p className="text-[11px] font-medium text-ink-500">Total Runs</p>
              <p className="mt-1 text-xl font-bold tabular-nums text-ink-900">
                {detailed.ai_usage.total_runs}
              </p>
            </div>
            <div className="nm-inset rounded-input p-3.5">
              <p className="text-[11px] font-medium text-semantic-success">
                Completed
              </p>
              <p className="mt-1 text-xl font-bold tabular-nums text-semantic-success">
                {detailed.ai_usage.completed_runs}
              </p>
            </div>
            <div className="nm-inset rounded-input p-3.5">
              <p className="text-[11px] font-medium text-semantic-error">
                Failed
              </p>
              <p className="mt-1 text-xl font-bold tabular-nums text-semantic-error">
                {detailed.ai_usage.failed_runs}
              </p>
            </div>
          </div>
          {detailed.ai_usage.by_provider.length === 0 ? (
            <p className="text-xs text-ink-500">
              No AI runs recorded yet for this organization.
            </p>
          ) : (
            <div className="space-y-2 text-xs">
              <p className="font-semibold text-ink-500">By Provider</p>
              {detailed.ai_usage.by_provider.map((p) => (
                <div
                  key={p.provider}
                  className="nm-raised-sm flex items-center justify-between rounded-input px-3.5 py-2.5"
                >
                  <span className="font-bold uppercase text-ink-900">
                    {p.provider}
                  </span>
                  <span className="text-ink-600">
                    {p.runs} run{p.runs === 1 ? "" : "s"} ·{" "}
                    {p.input_tokens + p.output_tokens} tok
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      <Card className="space-y-4 p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2.5">
            <span className="nm-inset flex h-8 w-8 items-center justify-center rounded-icon text-forest dark:text-sage">
              <Activity className="h-4 w-4" />
            </span>
            <h2 className="text-base font-semibold text-ink-900">
              Organization Activity Timeline
            </h2>
          </div>
          <Select
            aria-label="Filter activity by entity type"
            className="sm:w-52"
            value={entityFilter}
            onChange={(e) => {
              setEntityFilter(e.target.value);
              setPage(1);
            }}
          >
            {ENTITY_TYPES.map((t) => (
              <option key={t || "all"} value={t}>
                {t ? formatLabel(t) : "All entity types"}
              </option>
            ))}
          </Select>
        </div>

        {!logs || logs.items.length === 0 ? (
          <p className="py-6 text-center text-xs text-ink-500">
            No activity events match the selected filter.
          </p>
        ) : (
          <>
            <ul className="divide-y divide-border/70">
              {logs.items.map((ev) => (
                <li
                  key={ev.id}
                  className="flex flex-col gap-1.5 py-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <Badge tone="neutral">{formatLabel(ev.entity_type)}</Badge>
                    <span className="font-semibold text-ink-900">
                      {formatLabel(ev.action)}
                    </span>
                  </div>
                  <span className="text-xs text-ink-500">
                    {formatDate(ev.created_at)}
                  </span>
                </li>
              ))}
            </ul>
            <div className="flex items-center justify-between border-t border-border pt-3 text-xs text-ink-500">
              <span>
                Page {logs.page} of {Math.max(1, logs.total_pages)} ({logs.total}{" "}
                events)
              </span>
              <div className="flex gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  Previous
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={page >= logs.total_pages}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </Button>
              </div>
            </div>
          </>
        )}
      </Card>
    </div>
  );
}
