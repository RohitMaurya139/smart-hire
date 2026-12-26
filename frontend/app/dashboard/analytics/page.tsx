"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Activity, BarChart3 } from "lucide-react";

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
  PaginatedResponse,
} from "@/types/api";

const ENTITY_TYPES = [
  "",
  "job",
  "candidate",
  "application",
  "interview",
  "communication",
  "assistant",
];

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [logs, setLogs] = useState<PaginatedResponse<ActivityLogItem> | null>(null);
  const [entityFilter, setEntityFilter] = useState("");
  const [page, setPage] = useState(1);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<AnalyticsOverview>("/analytics/overview")
      .then(setData)
      .catch((err: unknown) =>
        setError(
          err instanceof Error ? err.message : "Failed to load analytics."
        )
      )
      .finally(() => setLoading(false));
  }, []);

  const loadLogs = useCallback(async () => {
    try {
      const params = new URLSearchParams({ page: String(page), page_size: "12" });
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
  if (error || !data) {
    return <Alert tone="error" message={error ?? "Analytics unavailable."} />;
  }

  const maxCount = Math.max(1, ...data.stage_breakdown.map((s) => s.count));
  const selectionRate =
    data.total_applications > 0
      ? Math.round((data.selected_count / data.total_applications) * 100)
      : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
          Analytics &amp; Activity Timeline
        </h1>
        <p className="mt-0.5 text-sm text-[#63716A]">
          Live metrics and append-only audit timeline computed directly from
          your organization&apos;s recruitment records.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="p-5">
          <p className="text-xs font-medium text-[#63716A]">Total Applications</p>
          <p className="mt-2 text-3xl font-bold text-[#172923]">
            {data.total_applications}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-[#63716A]">Active Openings</p>
          <p className="mt-2 text-3xl font-bold text-[#172923]">
            {data.active_jobs}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-[#63716A]">In Interview Stage</p>
          <p className="mt-2 text-3xl font-bold text-[#172923]">
            {data.interviews_stage_count}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-[#63716A]">Selection Rate</p>
          <p className="mt-2 text-3xl font-bold text-[#172923]">
            {selectionRate}%
          </p>
        </Card>
      </div>

      <Card className="p-6">
        <div className="mb-4 flex items-center gap-2">
          <BarChart3 className="h-4 w-4 text-[#173B32]" />
          <h2 className="text-sm font-semibold text-[#172923]">
            Hiring Funnel Distribution
          </h2>
        </div>
        <div className="space-y-3">
          {data.stage_breakdown.map((s) => (
            <div
              key={s.stage}
              className="grid grid-cols-[120px_1fr_40px] items-center gap-3 text-xs"
            >
              <span className="font-medium text-[#172923]">
                {formatLabel(s.stage)}
              </span>
              <div className="h-3 overflow-hidden rounded-full bg-[#EAF0E9]">
                <div
                  className="h-full rounded-full bg-[#173B32]"
                  style={{ width: `${Math.round((s.count / maxCount) * 100)}%` }}
                />
              </div>
              <span className="text-right font-semibold text-[#172923]">
                {s.count}
              </span>
            </div>
          ))}
        </div>
        <p className="mt-4 text-xs text-[#63716A]">
          Time-in-stage, time-to-hire, and interactive Recharts cohort views are
          scheduled for Phase 5.
        </p>
      </Card>

      <Card className="space-y-4 p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2">
            <Activity className="h-4 w-4 text-[#173B32]" />
            <h2 className="text-sm font-semibold text-[#172923]">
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
          <p className="py-6 text-center text-xs text-[#63716A]">
            No activity events match the selected filter.
          </p>
        ) : (
          <>
            <ul className="divide-y divide-[#E1E6DF]">
              {logs.items.map((ev) => (
                <li
                  key={ev.id}
                  className="flex flex-col gap-1.5 py-3 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <Badge tone="neutral">{formatLabel(ev.entity_type)}</Badge>
                    <span className="font-semibold text-[#172923]">
                      {formatLabel(ev.action)}
                    </span>
                  </div>
                  <span className="text-xs text-[#63716A]">
                    {formatDate(ev.created_at)}
                  </span>
                </li>
              ))}
            </ul>
            <div className="flex items-center justify-between border-t border-[#E1E6DF] pt-3 text-xs text-[#63716A]">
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
