"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  AlertCircle,
  CheckCircle2,
  ClipboardList,
  HelpCircle,
  KanbanSquare,
  SearchCheck,
} from "lucide-react";

import { cn } from "@/lib/utils";

type PreviewTab = "pipeline" | "evidence" | "interview";

const TABS: Array<{
  id: PreviewTab;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}> = [
  { id: "pipeline", label: "Pipeline View", icon: KanbanSquare },
  { id: "evidence", label: "Matching Evidence", icon: SearchCheck },
  { id: "interview", label: "Interview Prep", icon: ClipboardList },
];

export function ProductPreview({ compact = false }: { compact?: boolean }) {
  const [tab, setTab] = useState<PreviewTab>("pipeline");

  return (
    <div className="nm-raised-lg overflow-hidden rounded-panel text-left">
      {/* Window chrome */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border bg-soft-surface/90 px-4 py-3 sm:px-6">
        <div className="flex items-center gap-2.5">
          <span className="flex gap-1.5" aria-hidden="true">
            <span className="h-2.5 w-2.5 rounded-full bg-sage" />
            <span className="h-2.5 w-2.5 rounded-full bg-sage/70" />
            <span className="h-2.5 w-2.5 rounded-full bg-brass" />
          </span>
          <span className="text-xs font-medium text-ink-600">
            Kaveri Tech Solutions · Synthetic preview
          </span>
        </div>

        <div className="nm-inset flex items-center gap-1 rounded-input p-1">
          {TABS.map((t) => {
            const Icon = t.icon;
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={cn(
                  "relative inline-flex items-center gap-1.5 rounded-btn px-3 py-1.5 text-[11px] font-semibold transition-colors",
                  active
                    ? "text-ivory dark:text-evergreen"
                    : "text-ink-600 hover:text-ink-900"
                )}
              >
                {active && (
                  <motion.span
                    layoutId={compact ? "preview-tab-hero" : "preview-tab-main"}
                    className="absolute inset-0 rounded-btn bg-forest dark:bg-brand-600"
                    transition={{ type: "spring", stiffness: 460, damping: 35 }}
                  />
                )}
                <Icon className="relative z-10 h-3.5 w-3.5" />
                <span className="relative z-10 hidden sm:inline">
                  {t.label}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Interactive body */}
      <div
        className={cn(
          "bg-soft-forest p-5 sm:p-7",
          compact ? "min-h-[296px]" : "min-h-[346px]"
        )}
      >
        {tab === "pipeline" && (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-ink-900">
                  Senior Backend Engineer (Python / FastAPI)
                </p>
                <p className="text-xs text-ink-600">
                  Bengaluru · Hybrid · Human-controlled stage transitions
                </p>
              </div>
              <span className="rounded-full bg-[#EAF3EE] px-2.5 py-0.5 text-[11px] font-semibold text-[#1F6A4B] ring-1 ring-inset ring-[#C6DFD1] dark:bg-[#27835D]/20 dark:text-[#86E0B8] dark:ring-[#27835D]/35">
                Published
              </span>
            </div>

            <div className="grid gap-4 sm:grid-cols-3">
              {[
                {
                  stage: "Screening",
                  badge:
                    "bg-[#FBF4E7] text-[#9A6A22] ring-[#ECD9B4] dark:bg-[#A96D20]/20 dark:text-[#F4CA81] dark:ring-[#A96D20]/35",
                  items: [
                    {
                      name: "Vikram Deshmukh",
                      meta: "3.5 yrs · Pune",
                      note: "Resume parsed — human review",
                    },
                  ],
                },
                {
                  stage: "Shortlisted",
                  badge:
                    "bg-[#EAF0F6] text-[#355E84] ring-[#C9D8E8] dark:bg-[#376D9B]/20 dark:text-[#A4CEEF] dark:ring-[#376D9B]/35",
                  items: [
                    {
                      name: "Meera Nair",
                      meta: "3.0 yrs · Kochi",
                      note: "Shortlisted by recruiter",
                    },
                  ],
                },
                {
                  stage: "Interview",
                  badge:
                    "bg-[#EAF3EE] text-[#1F6A4B] ring-[#C6DFD1] dark:bg-[#27835D]/20 dark:text-[#86E0B8] dark:ring-[#27835D]/35",
                  items: [
                    {
                      name: "Rohan Kulkarni",
                      meta: "4.5 yrs · Bengaluru",
                      note: "Tech round prep ready",
                    },
                  ],
                },
              ].map((col) => (
                <div key={col.stage} className="nm-inset rounded-card p-3.5">
                  <div className="mb-3 flex items-center justify-between">
                    <span className="text-xs font-semibold text-ink-900">
                      {col.stage}
                    </span>
                    <span
                      className={cn(
                        "rounded-full px-2 py-0.5 text-[10px] font-semibold ring-1 ring-inset",
                        col.badge
                      )}
                    >
                      {col.items.length}
                    </span>
                  </div>
                  {col.items.map((item) => (
                    <div
                      key={item.name}
                      className="nm-raised-sm rounded-input p-3.5"
                    >
                      <p className="text-xs font-semibold text-ink-900">
                        {item.name}
                      </p>
                      <p className="mt-0.5 text-[11px] text-ink-500">
                        {item.meta}
                      </p>
                      <p className="mt-2.5 border-t border-border pt-2 text-[11px] text-ink-600">
                        {item.note}
                      </p>
                    </div>
                  ))}
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === "evidence" && (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-ink-900">
                  Requirement-by-Requirement Evidence · Rohan Kulkarni
                </p>
                <p className="text-xs text-ink-600">
                  Missing resume details are marked unknown — never proof a
                  candidate lacks the skill.
                </p>
              </div>
              <span className="nm-raised-sm rounded-full px-3 py-1 text-[11px] font-semibold text-ink-800">
                Sample AI-assisted output
              </span>
            </div>

            <div className="space-y-3">
              {[
                {
                  req: "FastAPI & REST APIs (Required)",
                  status: "Evidence found",
                  tone: "text-[#1F6A4B] bg-[#EAF3EE] ring-[#C6DFD1] dark:bg-[#27835D]/20 dark:text-[#86E0B8] dark:ring-[#27835D]/35",
                  Icon: CheckCircle2,
                  excerpt:
                    "“Built multi-tenant REST APIs using FastAPI and Pydantic v2 (Experience, p.1).”",
                },
                {
                  req: "PostgreSQL & SQLAlchemy (Required)",
                  status: "Needs verification",
                  tone: "text-[#9A6A22] bg-[#FBF4E7] ring-[#ECD9B4] dark:bg-[#A96D20]/20 dark:text-[#F4CA81] dark:ring-[#A96D20]/35",
                  Icon: AlertCircle,
                  excerpt:
                    "“Mentions relational SQL tuning; confirm SQLAlchemy 2.x depth during interview.”",
                },
                {
                  req: "Kubernetes (Preferred)",
                  status: "Not found in resume",
                  tone: "text-ink-600 bg-hover-surface ring-border",
                  Icon: HelpCircle,
                  excerpt:
                    "No explicit mention found. Treated as unknown until discussed with candidate.",
                },
              ].map((row) => (
                <div
                  key={row.req}
                  className="nm-raised-sm flex flex-col gap-2 rounded-input p-4 sm:flex-row sm:items-start sm:justify-between"
                >
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-ink-900">
                      {row.req}
                    </p>
                    <p className="mt-1 text-xs text-ink-600">{row.excerpt}</p>
                  </div>
                  <span
                    className={cn(
                      "inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ring-1 ring-inset",
                      row.tone
                    )}
                  >
                    <row.Icon className="h-3 w-3" />
                    {row.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === "interview" && (
          <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-ink-900">
                  Draft Interview Guide · Technical Round 1
                </p>
                <p className="text-xs text-ink-600">
                  Editable AI draft — human interviewer records final rubric
                  feedback.
                </p>
              </div>
              <span className="rounded-full bg-[#EAF0F6] px-2.5 py-0.5 text-[11px] font-semibold text-[#355E84] ring-1 ring-inset ring-[#C9D8E8] dark:bg-[#376D9B]/20 dark:text-[#A4CEEF] dark:ring-[#376D9B]/35">
                Awaiting human approval
              </span>
            </div>

            <div className="space-y-3">
              {[
                {
                  tag: "Technical",
                  q: "How would you enforce organization-level tenant isolation across FastAPI routes and SQLAlchemy queries?",
                  rubric:
                    "Look for: server-side membership lookup, repository filtering, cross-tenant tests.",
                },
                {
                  tag: "Behavioral",
                  q: "Describe a production bug caused by unexpected external API rate limits. How did you handle retries safely?",
                  rubric:
                    "Look for: bounded backoff, idempotency, clear error reporting without silent failures.",
                },
              ].map((item) => (
                <div
                  key={item.q}
                  className="nm-raised-sm rounded-input border-l-[3px] border-l-brass p-4"
                >
                  <span className="rounded-md bg-soft-green px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-forest dark:text-ivory">
                    {item.tag}
                  </span>
                  <p className="mt-2.5 text-xs font-semibold text-ink-900">
                    {item.q}
                  </p>
                  <p className="mt-1.5 text-[11px] text-ink-600">
                    {item.rubric}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
