"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Briefcase,
  CalendarClock,
  CheckCircle2,
  FileSearch,
  Globe,
  KanbanSquare,
  LayoutDashboard,
  Mail,
  Search,
  Settings,
  ShieldCheck,
  Sparkles,
  UserCheck,
  Users,
  UsersRound,
  Zap,
} from "lucide-react";

import { Badge, Card, Input } from "@/components/ui/primitives";
import { useAuth } from "@/features/auth/auth-context";
import { formatLabel } from "@/lib/utils";

type GuideCategory = "all" | "workflow" | "ai" | "admin";

interface FeatureGuide {
  id: string;
  title: string;
  href: string;
  linkLabel: string;
  category: Exclude<GuideCategory, "all">;
  badge: string;
  icon: React.ComponentType<{ className?: string }>;
  summary: string;
  steps: string[];
  goodToKnow: string;
}

const QUICK_STEPS = [
  {
    step: "1",
    title: "Publish a Job",
    detail: "Add structured required and preferred skills, then set status to Published.",
  },
  {
    step: "2",
    title: "Collect Resumes",
    detail: "Share /jobs for public applications, add manually, or bulk-upload up to 50 PDF/DOCX files.",
  },
  {
    step: "3",
    title: "Review Evidence",
    detail: "Check extracted skills and requirement-by-requirement evidence before shortlisting.",
  },
  {
    step: "4",
    title: "Move Pipeline",
    detail: "Drag candidates across stages; Autopilot drafts questions, invites, and checklists.",
  },
  {
    step: "5",
    title: "Approve & Send",
    detail: "Review every interview question and email draft before approving or sending.",
  },
  {
    step: "6",
    title: "Onboard & Measure",
    detail: "Complete onboarding checklists and track hiring funnel metrics in Analytics.",
  },
];

const FEATURE_GUIDES: FeatureGuide[] = [
  {
    id: "overview",
    title: "Overview Dashboard",
    href: "/dashboard",
    linkLabel: "Open Overview",
    category: "workflow",
    badge: "Start Here",
    icon: LayoutDashboard,
    summary:
      "Your live daily snapshot showing active jobs, total candidates, open applications, human-recorded selections, pipeline stage breakdown, and top jobs.",
    steps: [
      "Check the AI Engine badge in the top-right to see whether SmartHire is running in mock mode or with a configured free-tier LLM.",
      "Review Pipeline Stage Breakdown to spot candidates waiting in Applied, Screening, or Interview.",
      "Use the Quick Action menu in the top bar to jump straight to creating a job, adding a candidate, inviting a teammate, or viewing /jobs.",
    ],
    goodToKnow:
      "Click the bell icon in the top bar anytime to view the most recent workspace audit events.",
  },
  {
    id: "jobs",
    title: "Jobs & Talent Rediscovery",
    href: "/dashboard/jobs",
    linkLabel: "Open Jobs",
    category: "workflow",
    badge: "Core Hiring",
    icon: Briefcase,
    summary:
      "Create, edit, publish, pause, close, or archive job openings with structured required and preferred requirements — plus rediscover relevant past candidates.",
    steps: [
      "Click Create Job and fill title, department, location, work mode, employment type, description, and structured required/preferred skills with weights.",
      "Change the job status to Published so it appears on your public job board (/jobs).",
      "Open Rediscover Talent on any job to find unlinked past candidates ranked by semantic similarity and shared skills.",
      "Click Invite to Job on a rediscovered candidate to link them to the role without re-entering their profile.",
    ],
    goodToKnow:
      "Structured job requirements drive explainable resume matching and gap-based interview questions automatically.",
  },
  {
    id: "public-board",
    title: "Public Job Board (/jobs)",
    href: "/jobs",
    linkLabel: "View Public Board",
    category: "workflow",
    badge: "Candidate Facing",
    icon: Globe,
    summary:
      "The public page candidates visit to browse your published roles and apply with their PDF or DOCX resume and required privacy consent.",
    steps: [
      "Share the /jobs link with applicants, on LinkedIn, or inside job posts.",
      "Candidates pick a published role, fill contact details, upload a PDF or DOCX resume, and must check the consent checkbox to submit.",
      "Once submitted, the application appears automatically inside your workspace pipeline.",
    ],
    goodToKnow:
      "Internal match coverage percentages are kept strictly private and are never shown to public applicants.",
  },
  {
    id: "resumes",
    title: "Resume Intelligence & Bulk Triage",
    href: "/dashboard/resumes",
    linkLabel: "Open Resume Intelligence",
    category: "ai",
    badge: "AI + Automation",
    icon: FileSearch,
    summary:
      "Upload individual resumes or drag-and-drop up to 50 PDF/DOCX resumes at once for safe text extraction, structured profile parsing, and evidence-based matching.",
    steps: [
      "Select a target job and drag multiple PDF/DOCX resumes into the bulk uploader to triage a whole batch in one pass.",
      "Corrupt or unsupported files are isolated as failed so they never block valid resumes in the same batch.",
      "Review the triage table sorted by requirement coverage and click Shortlist or Interview directly once verified.",
      "Inspect parsed skills, experience, education, and matching evidence excerpts (evidence found, needs verification, or not found).",
    ],
    goodToKnow:
      "A skill marked 'not found' only means it was not detected in the resume — never proof the candidate lacks the skill.",
  },
  {
    id: "candidates",
    title: "Candidates Directory",
    href: "/dashboard/candidates",
    linkLabel: "Open Candidates",
    category: "workflow",
    badge: "Core Hiring",
    icon: Users,
    summary:
      "Central searchable database of every candidate in your organization, including manual additions, resume-parsed profiles, consent status, and linked applications.",
    steps: [
      "Click Add Candidate to record a referral or sourced profile; optionally select a job right away to create an application and trigger Autopilot.",
      "Filter candidates by search term, location, minimum/maximum years of experience, skill, or consent status.",
      "Open a candidate profile to review or edit fields manually — human edits are preserved separately from AI extraction.",
      "Owners and Admins can click Export CSV for a privacy-safe spreadsheet (email, phone, and resume text are omitted automatically).",
    ],
    goodToKnow:
      "Every candidate belongs strictly to your organization workspace and is never visible to other companies.",
  },
  {
    id: "applications",
    title: "Applications & Kanban Pipeline",
    href: "/dashboard/applications",
    linkLabel: "Open Applications",
    category: "workflow",
    badge: "Autopilot Trigger",
    icon: KanbanSquare,
    summary:
      "Visual drag-and-drop hiring board across Applied, Screening, Shortlisted, Interview, Selected, Rejected, and Withdrawn stages with mandatory human confirmation.",
    steps: [
      "Drag a candidate card into a new column (or use the accessible stage dropdown on the card).",
      "Confirm the stage change and optionally enter a short human decision reason for the audit trail.",
      "Watch the Autopilot summary toast after moving a stage — it lists every draft, interview pack, or onboarding record prepared automatically.",
      "Save private recruiter notes on any application card for your hiring team.",
    ],
    goodToKnow:
      "AI can never move, shortlist, hire, or reject a candidate automatically — every stage transition is a recorded human decision.",
  },
  {
    id: "interviews",
    title: "Interviews & Rubrics",
    href: "/dashboard/interviews",
    linkLabel: "Open Interviews",
    category: "ai",
    badge: "Human Review",
    icon: CalendarClock,
    summary:
      "Schedule and reschedule interview rounds, generate role- and gap-specific question packs with evaluation rubrics, and collect separate human interviewer feedback.",
    steps: [
      "Schedule a round manually or open the draft round Autopilot created when you moved a candidate to Interview.",
      "Set or update the date/time, timezone, duration, meeting link, and status (scheduled, rescheduled, completed, cancelled).",
      "Review AI-generated technical, behavioral, and HR questions — every AI question starts unapproved until a human approves or edits it.",
      "Record independent human feedback (strengths, concerns, recommendation) clearly separated from AI suggestions.",
    ],
    goodToKnow:
      "Updating the interview date/time or meeting link refreshes the invitation draft text automatically.",
  },
  {
    id: "communications",
    title: "Communications & Email Sending",
    href: "/dashboard/communications",
    linkLabel: "Open Communications",
    category: "ai",
    badge: "Approval Gate",
    icon: Mail,
    summary:
      "Draft, edit, approve, copy, or send candidate emails (confirmations, interview invitations, status updates, follow-ups) with a strict human approval gate.",
    steps: [
      "Check the status banner at the top to see whether your workspace is in Sandbox mode (logs locally) or Live SMTP mode (sends via configured SMTP).",
      "Open an Autopilot-queued draft or click Draft New Email for any application.",
      "Replace bracketed placeholders like [Confirm Date/Time] or [Insert Video Link]. Editing an approved draft resets it back to draft for safety.",
      "Click Approve first, then copy the text or click Send — sending is blocked until approved and locked once sent.",
    ],
    goodToKnow:
      "No email is ever sent automatically by AI or Autopilot; SMTP credentials stay strictly on the backend.",
  },
  {
    id: "onboarding",
    title: "Onboarding & Offer Drafts",
    href: "/dashboard/onboarding",
    linkLabel: "Open Onboarding",
    category: "workflow",
    badge: "Post-Selection",
    icon: UserCheck,
    summary:
      "Manage human-selected candidates from offer preparation through joining day using a structured onboarding checklist and internal offer summary draft.",
    steps: [
      "When you move a candidate to Selected with Autopilot enabled, an onboarding record is created automatically with a default checklist and offer draft.",
      "Update the tentative joining date, check off completed onboarding tasks, and refine the internal offer summary.",
      "Track status from pending through in_progress and completed.",
    ],
    goodToKnow:
      "Do not collect sensitive government identity documents inside SmartHire unless your organization has an approved storage policy.",
  },
  {
    id: "assistant",
    title: "AI Assistant & JD Draft Studio",
    href: "/dashboard/assistant",
    linkLabel: "Open AI Assistant",
    category: "ai",
    badge: "LangGraph Agent",
    icon: Sparkles,
    summary:
      "Multi-step recruiter copilot powered by a stateful LangGraph agent with allowlisted workspace tools, live execution tracing, and a dedicated JD Draft Studio.",
    steps: [
      "In the Chat tab, try prompts like 'Summarize our hiring pipeline' or 'Prepare interview questions and invite drafts for top 2 Python applicants'.",
      "Expand the Execution Trace under any reply to verify the exact tools run inside your workspace.",
      "Prompts asking to auto-reject, auto-hire, or auto-send are blocked by the policy guardrail and require explicit human action.",
      "Switch to the JD Draft Studio tab to generate a role description, structured requirements, and inclusive-language notes (review before publishing).",
    ],
    goodToKnow:
      "Every assistant tool is strictly scoped to your organization and can never execute raw SQL or bypass backend permissions.",
  },
  {
    id: "analytics",
    title: "Analytics & Activity Timeline",
    href: "/dashboard/analytics",
    linkLabel: "Open Analytics",
    category: "admin",
    badge: "Insights",
    icon: BarChart3,
    summary:
      "Interactive recruitment metrics built strictly from your workspace data: hiring funnel, daily application trend, applications by job, conversion rates, AI usage, and audit logs.",
    steps: [
      "Review stage-by-stage conversion and time-to-hire metrics to spot bottlenecks in screening or scheduling.",
      "Monitor AI usage metering (ai_runs grouped by provider and task) to keep track of free-tier usage.",
      "Use the paginated Organization Activity Timeline at the bottom to audit who changed stages, edited drafts, invited members, or ran AI tasks.",
    ],
    goodToKnow:
      "All charts reflect real organization-scoped records — no fabricated benchmarks or external data.",
  },
  {
    id: "team",
    title: "Team & Access Control",
    href: "/dashboard/team",
    linkLabel: "Open Team",
    category: "admin",
    badge: "Owner / Admin",
    icon: UsersRound,
    summary:
      "Invite colleagues into your workspace, assign role-based permissions, revoke pending invites, and deactivate or reactivate members with full audit logging.",
    steps: [
      "Owners/Admins enter the colleague's exact Gmail address, choose a role (Recruiter, Interviewer, or Admin), and click Send Invite.",
      "Copy the one-time invite token shown in the banner (expires in 7 days) and share it securely with your colleague.",
      "Ask your colleague to click Continue with Google on /login using that exact email, choose Accept Invitation on /onboarding, paste the token, and join.",
      "Use the dropdown beside any member to change roles, or click Deactivate / Revoke when access is no longer needed (the last active owner is always protected).",
    ],
    goodToKnow:
      "New invited teammates should sign in via Google (not email/password /register, which creates a separate workspace).",
  },
  {
    id: "settings",
    title: "Workspace Settings & Autopilot",
    href: "/dashboard/settings",
    linkLabel: "Open Settings",
    category: "admin",
    badge: "Configuration",
    icon: Settings,
    summary:
      "Configure company profile details, default timezone (for interviews), currency, candidate data retention period, and the organization-wide Autopilot switch.",
    steps: [
      "Set your default timezone (e.g., Asia/Kolkata) so scheduled interview invitations stay unambiguous.",
      "Adjust candidate retention days to match your organization's privacy policy.",
      "Toggle Autopilot on or off anytime — turning it off leaves all stage changes, matching, and drafting strictly manual.",
    ],
    goodToKnow:
      "Only Owners and Admins can save changes to organization settings; other roles have read-only visibility.",
  },
];

const AUTOPILOT_RULES = [
  {
    event: "Public Apply, Manual Add (with job), or Bulk Upload",
    actions:
      "Runs explainable job matching internally + queues an editable application_confirmation email draft.",
    humanControl: "Match score stays private from applicant; email waits as draft.",
  },
  {
    event: "Move Stage → Shortlisted",
    actions: "Queues a polite status_update email draft.",
    humanControl: "Edit and approve before copying or sending.",
  },
  {
    event: "Move Stage → Interview",
    actions:
      "Creates draft Technical Round 1 + generates 4 gap-based questions + queues interview_invitation draft.",
    humanControl: "All questions start unapproved; confirm date/link before sending.",
  },
  {
    event: "Move Stage → Selected",
    actions:
      "Initializes an Onboarding checklist + internal offer summary draft + warm follow-up email draft.",
    humanControl: "Fill final offer terms manually; human owns offer approval.",
  },
  {
    event: "Move Stage → Rejected",
    actions: "Queues a respectful status_update email draft.",
    humanControl: "Rejection itself is manual; draft is never auto-sent.",
  },
];

const ROLE_ROWS = [
  {
    role: "Owner",
    permissions:
      "Full workspace control: jobs, resumes, candidates, pipeline, interviews, comms, onboarding, AI assistant, analytics, CSV export, team/roles, settings, and protected last-owner status.",
  },
  {
    role: "Admin",
    permissions:
      "Same hiring and administration capabilities as Owner (invites, role updates, CSV export, settings), except cannot remove the last active Owner.",
  },
  {
    role: "Recruiter (HR)",
    permissions:
      "Runs the full hiring lifecycle: jobs, public board management, bulk resume triage, candidates, pipeline, interviews, communications, onboarding, AI assistant, and analytics.",
  },
  {
    role: "Interviewer",
    permissions:
      "Focused interview workspace access to review assigned interviews, rubrics, and submit feedback without workspace administration rights.",
  },
];

const CATEGORY_TABS: Array<{ id: GuideCategory; label: string }> = [
  { id: "all", label: "All Features" },
  { id: "workflow", label: "Hiring Workflow" },
  { id: "ai", label: "AI & Automation" },
  { id: "admin", label: "Team & Admin" },
];

export default function HowToUsePage() {
  const { context } = useAuth();
  const [category, setCategory] = useState<GuideCategory>("all");
  const [query, setQuery] = useState("");

  const filteredGuides = useMemo(() => {
    const q = query.trim().toLowerCase();
    return FEATURE_GUIDES.filter((item) => {
      if (category !== "all" && item.category !== category) return false;
      if (!q) return true;
      return (
        item.title.toLowerCase().includes(q) ||
        item.summary.toLowerCase().includes(q) ||
        item.badge.toLowerCase().includes(q) ||
        item.steps.some((s) => s.toLowerCase().includes(q)) ||
        item.goodToKnow.toLowerCase().includes(q)
      );
    });
  }, [category, query]);

  return (
    <div className="space-y-8">
      {/* Editorial Deep Evergreen Hero Banner */}
      <section className="rounded-panel bg-[#102B25] px-6 py-7 text-[#F5F1E8] shadow-raised-lg sm:px-8 sm:py-8">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-[#B79A62]/40 bg-[#173B32] px-3 py-1 text-xs font-medium text-[#F5F1E8]">
              <BookOpen className="h-3.5 w-3.5 text-[#B79A62]" />
              HR Onboarding &amp; Feature Handbook
            </div>
            <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
              How to Use SmartHire
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-[#A8B8A7] sm:text-[15px]">
              Welcome to{" "}
              <span className="font-medium text-[#F5F1E8]">
                {context?.organization.name ?? "your workspace"}
              </span>
              . This guide explains every tab, workflow, and automation so a new
              HR teammate can start managing hiring confidently in minutes.
            </p>
          </div>
          {context && (
            <div className="shrink-0 rounded-xl border border-white/10 bg-[#173B32] px-4 py-3 text-xs">
              <p className="text-[#A8B8A7]">Your current role</p>
              <p className="mt-0.5 text-sm font-semibold text-[#F5F1E8]">
                {formatLabel(context.role)}
              </p>
            </div>
          )}
        </div>
      </section>

      {/* Quick-Start 6-Step Flow */}
      <section className="space-y-3">
        <div>
          <h2 className="text-lg font-semibold text-ink-900">
            Quick-Start Hiring Flow (6 Steps)
          </h2>
          <p className="text-sm text-ink-600">
            The core rule of SmartHire: automate 90% of repetitive setup, keep
            every hiring decision with your team.
          </p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {QUICK_STEPS.map((item) => (
            <Card key={item.step} className="p-4">
              <div className="flex items-start gap-3">
                <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-btn bg-forest text-xs font-bold text-ivory dark:bg-brand-600 dark:text-evergreen">
                  {item.step}
                </span>
                <div>
                  <h3 className="text-sm font-semibold text-ink-900">
                    {item.title}
                  </h3>
                  <p className="mt-1 text-xs leading-relaxed text-ink-600">
                    {item.detail}
                  </p>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </section>

      {/* Filter & Search Bar */}
      <section className="space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-lg font-semibold text-ink-900">
              Complete Feature Guide ({filteredGuides.length})
            </h2>
            <p className="text-sm text-ink-600">
              Explore every workspace tab and click directly into the feature to
              try it.
            </p>
          </div>
          <div className="relative w-full sm:w-64">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-500" />
            <Input
              type="search"
              placeholder="Search features or steps..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="pl-9"
              aria-label="Search feature guide"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {CATEGORY_TABS.map((tab) => {
            const active = category === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setCategory(tab.id)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${
                  active
                    ? "border-forest dark:border-sage bg-forest text-ivory dark:bg-brand-600 dark:text-evergreen"
                    : "border-border bg-white text-ink-600 hover:bg-hover-surface hover:text-ink-900"
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </div>

        {filteredGuides.length === 0 ? (
          <Card className="p-8 text-center">
            <p className="text-sm font-medium text-ink-900">
              No guide sections match &ldquo;{query}&rdquo;.
            </p>
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setCategory("all");
              }}
              className="mt-2 text-xs font-medium text-forest dark:text-sage underline underline-offset-2"
            >
              Clear search and filters
            </button>
          </Card>
        ) : (
          <div className="grid gap-4 lg:grid-cols-2">
            {filteredGuides.map((guide) => {
              const Icon = guide.icon;
              return (
                <Card
                  key={guide.id}
                  id={guide.id}
                  className="flex h-full flex-col p-5"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-start gap-3">
                      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-soft-green text-forest dark:text-sage">
                        <Icon className="h-4 w-4" />
                      </span>
                      <div>
                        <h3 className="text-base font-semibold text-ink-900">
                          {guide.title}
                        </h3>
                        <Badge tone="neutral">{guide.badge}</Badge>
                      </div>
                    </div>
                  </div>

                  <p className="mt-3 text-sm leading-relaxed text-ink-600">
                    {guide.summary}
                  </p>

                  <ol className="mt-4 space-y-2 text-xs leading-relaxed text-ink-900">
                    {guide.steps.map((step, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full bg-soft-green text-[10px] font-semibold text-forest dark:text-sage">
                          {idx + 1}
                        </span>
                        <span>{step}</span>
                      </li>
                    ))}
                  </ol>

                  <div className="mt-4 rounded-xl bg-soft-surface px-3 py-2.5 text-xs text-ink-600">
                    <span className="font-semibold text-ink-900">
                      Good to know:{" "}
                    </span>
                    {guide.goodToKnow}
                  </div>

                  <div className="mt-auto pt-4">
                    <Link
                      href={guide.href}
                      className="inline-flex items-center gap-1.5 text-xs font-semibold text-forest dark:text-sage transition-colors hover:text-ink-900"
                    >
                      {guide.linkLabel}
                      <ArrowRight className="h-3.5 w-3.5" />
                    </Link>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </section>

      {/* Autopilot Cheat Sheet */}
      <section className="space-y-3">
        <div className="flex items-center gap-2">
          <Zap className="h-4 w-4 text-[#B79A62]" />
          <h2 className="text-lg font-semibold text-ink-900">
            What Autopilot Prepares Automatically
          </h2>
        </div>
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-border bg-soft-surface text-ink-900">
                  <th className="px-4 py-3 font-semibold">Trigger Event</th>
                  <th className="px-4 py-3 font-semibold">
                    Automatic Preparation
                  </th>
                  <th className="px-4 py-3 font-semibold">Human Control</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/70">
                {AUTOPILOT_RULES.map((row) => (
                  <tr key={row.event} className="bg-white">
                    <td className="px-4 py-3 font-medium text-ink-900">
                      {row.event}
                    </td>
                    <td className="px-4 py-3 text-ink-600">{row.actions}</td>
                    <td className="px-4 py-3 text-forest dark:text-sage">
                      {row.humanControl}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </section>

      {/* Roles & Responsible AI Side-by-Side */}
      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <div className="mb-3 flex items-center gap-2">
            <UsersRound className="h-4 w-4 text-forest dark:text-sage" />
            <h2 className="text-base font-semibold text-ink-900">
              Team Roles &amp; Permissions
            </h2>
          </div>
          <div className="divide-y divide-border/70">
            {ROLE_ROWS.map((item) => (
              <div key={item.role} className="py-3 first:pt-0 last:pb-0">
                <p className="text-sm font-semibold text-ink-900">
                  {item.role}
                </p>
                <p className="mt-0.5 text-xs leading-relaxed text-ink-600">
                  {item.permissions}
                </p>
              </div>
            ))}
          </div>
        </Card>

        <Card className="border-forest dark:border-sage/20 bg-soft-green p-5">
          <div className="mb-3 flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-forest dark:text-sage" />
            <h2 className="text-base font-semibold text-ink-900">
              Responsible AI &amp; Privacy Rules
            </h2>
          </div>
          <ul className="space-y-2.5 text-xs leading-relaxed text-ink-900">
            {[
              "AI never autonomously hires, rejects, hides, or messages a candidate — a human always confirms.",
              "Matching and scoring never use age, gender, religion, caste, ethnicity, disability, marital status, or photos.",
              "Missing information in a resume is treated as 'not found / unknown', never proof a candidate lacks a skill.",
              "All AI-generated profiles, match evidence, interview questions, and email drafts remain editable by your team.",
              "Every organization's data is strictly isolated and sensitive actions are recorded in the audit log.",
            ].map((rule) => (
              <li key={rule} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#27835D]" />
                <span>{rule}</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
