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
    <div className="overflow-hidden rounded-2xl border border-[#E1E6DF] bg-white text-left shadow-xl shadow-[#102B25]/10">
      {/* Window chrome */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E1E6DF] bg-[#EAF0E9]/60 px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="flex gap-1.5" aria-hidden="true">
            <span className="h-2.5 w-2.5 rounded-full bg-[#A8B8A7]" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#A8B8A7]/70" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#B79A62]" />
          </span>
          <span className="ml-2 text-xs font-medium text-[#63716A]">
            Kaveri Tech Solutions · Synthetic preview
          </span>
        </div>

        <div className="flex items-center gap-1 rounded-lg border border-[#E1E6DF] bg-white p-0.5">
          {TABS.map((t) => {
            const Icon = t.icon;
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={cn(
                  "relative inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-[11px] font-medium transition-colors",
                  active
                    ? "text-[#F5F1E8]"
                    : "text-[#63716A] hover:text-[#172923]"
                )}
              >
                {active && (
                  <motion.span
                    layoutId={compact ? "preview-tab-hero" : "preview-tab-main"}
                    className="absolute inset-0 rounded-md bg-[#173B32]"
                    transition={{ type: "spring", stiffness: 450, damping: 34 }}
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
          "p-4 sm:p-6",
          compact ? "min-h-[290px]" : "min-h-[340px]"
        )}
      >
        {tab === "pipeline" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-[#172923]">
                  Senior Backend Engineer (Python / FastAPI)
                </p>
                <p className="text-xs text-[#63716A]">
                  Bengaluru · Hybrid · Human-controlled stage transitions
                </p>
              </div>
              <span className="rounded-full bg-[#EAF3EE] px-2.5 py-0.5 text-[11px] font-medium text-[#1F6A4B] ring-1 ring-inset ring-[#C6DFD1]">
                Published
              </span>
            </div>

            <div className="grid gap-3 sm:grid-cols-3">
              {[
                {
                  stage: "Screening",
                  badge: "bg-[#FBF4E7] text-[#9A6A22] ring-[#ECD9B4]",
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
                  badge: "bg-[#EAF0F6] text-[#355E84] ring-[#C9D8E8]",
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
                  badge: "bg-[#EAF3EE] text-[#1F6A4B] ring-[#C6DFD1]",
                  items: [
                    {
                      name: "Rohan Kulkarni",
                      meta: "4.5 yrs · Bengaluru",
                      note: "Tech round prep ready",
                    },
                  ],
                },
              ].map((col) => (
                <div
                  key={col.stage}
                  className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/60 p-3"
                >
                  <div className="mb-2.5 flex items-center justify-between">
                    <span className="text-xs font-semibold text-[#172923]">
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
                      className="rounded-lg border border-[#E1E6DF] bg-white p-3 shadow-sm"
                    >
                      <p className="text-xs font-semibold text-[#172923]">
                        {item.name}
                      </p>
                      <p className="mt-0.5 text-[11px] text-[#63716A]">
                        {item.meta}
                      </p>
                      <p className="mt-2 border-t border-[#EDF2EC] pt-2 text-[11px] text-[#63716A]">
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
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-[#172923]">
                  Requirement-by-Requirement Evidence · Rohan Kulkarni
                </p>
                <p className="text-xs text-[#63716A]">
                  Missing resume details are marked unknown — never proof a
                  candidate lacks the skill.
                </p>
              </div>
              <span className="rounded-full bg-[#EDF2EC] px-2.5 py-0.5 text-[11px] font-medium text-[#172923]">
                Sample AI-assisted output
              </span>
            </div>

            <div className="divide-y divide-[#E1E6DF] rounded-xl border border-[#E1E6DF]">
              {[
                {
                  req: "FastAPI & REST APIs (Required)",
                  status: "Evidence found",
                  tone: "text-[#1F6A4B] bg-[#EAF3EE] ring-[#C6DFD1]",
                  Icon: CheckCircle2,
                  excerpt:
                    "“Built multi-tenant REST APIs using FastAPI and Pydantic v2 (Experience, p.1).”",
                },
                {
                  req: "PostgreSQL & SQLAlchemy (Required)",
                  status: "Needs verification",
                  tone: "text-[#9A6A22] bg-[#FBF4E7] ring-[#ECD9B4]",
                  Icon: AlertCircle,
                  excerpt:
                    "“Mentions relational SQL tuning; confirm SQLAlchemy 2.x depth during interview.”",
                },
                {
                  req: "Kubernetes (Preferred)",
                  status: "Not found in resume",
                  tone: "text-[#63716A] bg-[#EDF2EC] ring-[#E1E6DF]",
                  Icon: HelpCircle,
                  excerpt:
                    "No explicit mention found. Treated as unknown until discussed with candidate.",
                },
              ].map((row) => (
                <div
                  key={row.req}
                  className="flex flex-col gap-2 p-3.5 sm:flex-row sm:items-start sm:justify-between"
                >
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-[#172923]">
                      {row.req}
                    </p>
                    <p className="mt-1 text-xs text-[#63716A]">{row.excerpt}</p>
                  </div>
                  <span
                    className={cn(
                      "inline-flex shrink-0 items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-medium ring-1 ring-inset",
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
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-sm font-semibold text-[#172923]">
                  Draft Interview Guide · Technical Round 1
                </p>
                <p className="text-xs text-[#63716A]">
                  Editable AI draft — human interviewer records final rubric
                  feedback.
                </p>
              </div>
              <span className="rounded-full bg-[#EAF0F6] px-2.5 py-0.5 text-[11px] font-medium text-[#355E84] ring-1 ring-inset ring-[#C9D8E8]">
                Awaiting human approval
              </span>
            </div>

            <div className="space-y-2.5">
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
                  className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/55 p-3.5"
                >
                  <span className="rounded bg-white px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-[#173B32] ring-1 ring-inset ring-[#E1E6DF]">
                    {item.tag}
                  </span>
                  <p className="mt-2 text-xs font-medium text-[#172923]">
                    {item.q}
                  </p>
                  <p className="mt-1.5 text-[11px] text-[#63716A]">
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
