"use client";

import React, { useEffect, useState } from "react";
import { BarChart3 } from "lucide-react";

import { Alert, Card, PageLoader } from "@/components/ui/primitives";
import { apiRequest } from "@/lib/api";
import { formatLabel } from "@/lib/utils";
import type { AnalyticsOverview } from "@/types/api";

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsOverview | null>(null);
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
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">
          Analytics
        </h1>
        <p className="mt-0.5 text-sm text-ink-500">
          Live metrics computed directly from your organization&apos;s
          recruitment records.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="p-5">
          <p className="text-xs font-medium text-ink-500">Total Applications</p>
          <p className="mt-2 text-3xl font-bold text-ink-900">
            {data.total_applications}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-ink-500">Active Openings</p>
          <p className="mt-2 text-3xl font-bold text-ink-900">
            {data.active_jobs}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-ink-500">In Interview Stage</p>
          <p className="mt-2 text-3xl font-bold text-ink-900">
            {data.interviews_stage_count}
          </p>
        </Card>
        <Card className="p-5">
          <p className="text-xs font-medium text-ink-500">Selection Rate</p>
          <p className="mt-2 text-3xl font-bold text-ink-900">
            {selectionRate}%
          </p>
        </Card>
      </div>

      <Card className="p-6">
        <div className="mb-4 flex items-center gap-2">
          <BarChart3 className="h-4 w-4 text-brand-600" />
          <h2 className="text-sm font-semibold text-ink-900">
            Hiring Funnel Distribution
          </h2>
        </div>
        <div className="space-y-3">
          {data.stage_breakdown.map((s) => (
            <div
              key={s.stage}
              className="grid grid-cols-[120px_1fr_40px] items-center gap-3 text-xs"
            >
              <span className="font-medium text-ink-700">
                {formatLabel(s.stage)}
              </span>
              <div className="h-3 overflow-hidden rounded-full bg-ink-100">
                <div
                  className="h-full rounded-full bg-brand-600"
                  style={{ width: `${Math.round((s.count / maxCount) * 100)}%` }}
                />
              </div>
              <span className="text-right font-semibold text-ink-900">
                {s.count}
              </span>
            </div>
          ))}
        </div>
        <p className="mt-4 text-xs text-ink-500">
          Time-in-stage, time-to-hire, and interactive Recharts cohort views are
          scheduled for Phase 5.
        </p>
      </Card>
    </div>
  );
}
