import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  Briefcase,
  CheckCircle2,
  ClipboardCheck,
  FileSearch,
  KanbanSquare,
  Layers,
  Lock,
  Mail,
  MessageSquareText,
  Scale,
  SearchCheck,
  ShieldCheck,
  Sparkles,
  UserCheck,
  XCircle,
} from "lucide-react";

import {
  AmbientGlow,
  FloatingSurface,
  InsetSurface,
  SoftArcAccent,
  SoftForestBackground,
} from "@/components/background/soft-forest-background";
import { ProductPreview } from "@/components/marketing/dashboard-preview";
import { FaqAccordion } from "@/components/marketing/faq-accordion";
import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";
import {
  FadeIn,
  HeadingReveal,
  ScrollReveal,
  StaggerContainer,
  StaggerItem,
} from "@/components/motion/motion-primitives";

const FEATURES = [
  {
    icon: FileSearch,
    title: "AI Resume Intelligence",
    desc: "Single & bulk PDF/DOCX ingestion with strict validation, local text extraction, and triage review.",
    status: "Live",
  },
  {
    icon: ClipboardCheck,
    title: "AI Resume Parsing",
    desc: "Extracts education, experience, skills, and projects into validated schemas with source provenance.",
    status: "Live",
  },
  {
    icon: SearchCheck,
    title: "Explainable Candidate Matching",
    desc: "Requirement-by-requirement evidence excerpts — labeling missing details unknown, never negative.",
    status: "Live",
  },
  {
    icon: KanbanSquare,
    title: "Recruitment Pipeline",
    desc: "Drag-and-drop Kanban stage progression with confirmation notes and append-only audit logs.",
    status: "Live",
  },
  {
    icon: MessageSquareText,
    title: "AI Interview Assistant",
    desc: "Role-specific technical, behavioral, and HR question drafts with rubrics kept separate from human ratings.",
    status: "Live",
  },
  {
    icon: Mail,
    title: "Communication Automation",
    desc: "Human-edited confirmations, invites, and follow-up drafts with approval gates and Custom SMTP.",
    status: "Live",
  },
  {
    icon: BarChart3,
    title: "Recruitment Analytics",
    desc: "Organization-scoped KPIs, Recharts hiring funnel, daily trends, time-to-hire, and AI usage metering.",
    status: "Live",
  },
  {
    icon: Sparkles,
    title: "AI Recruiter Assistant",
    desc: "Multi-step LangGraph workspace agent using allowlisted, tenant-scoped tools with human confirmation.",
    status: "Live",
  },
];

const STEPS = [
  {
    step: "01",
    title: "Create a job",
    desc: "Define role details and structured required vs. preferred criteria with transparent weights.",
  },
  {
    step: "02",
    title: "Collect resumes",
    desc: "Add candidates manually, publish to your job board, or bulk-upload PDF/DOCX resumes securely.",
  },
  {
    step: "03",
    title: "Analyze candidate info",
    desc: "Parse job-relevant facts into validated profiles with original AI output kept separate from edits.",
  },
  {
    step: "04",
    title: "Review matching evidence",
    desc: "Inspect exact excerpts marked evidence found, needs verification, or not found in resume.",
  },
  {
    step: "05",
    title: "Manage interviews",
    desc: "Schedule rounds, prepare structured questions, and record independent human rubric feedback.",
  },
  {
    step: "06",
    title: "Track hiring progress",
    desc: "Move applications manually across pipeline stages with live analytics, onboarding, and full audit history.",
  },
];

const WORKFLOWS = [
  {
    title: "Resume Processing & Bulk Triage",
    desc: "Validates files, extracts text locally, runs structured extraction with Pydantic validation, isolates partial failures, and sorts triage queues by documented evidence.",
  },
  {
    title: "Evidence Matching & Rediscovery",
    desc: "Evaluates each structured job requirement independently, computes deterministic coverage in Python, and surfaces past unlinked talent via bias-free semantic embeddings.",
  },
  {
    title: "Interview & Communication Automation",
    desc: "Autopilot prepares unapproved interview guides, onboarding checklists, and editable email drafts — every send or stage decision awaits explicit human approval.",
  },
  {
    title: "LangGraph Recruiter Assistant",
    desc: "Chains allowlisted, tenant-scoped tools across pipeline summaries, candidate search, evidence checks, and draft preparation with visible step-by-step execution traces.",
  },
];

export default function LandingPage() {
  return (
    <SoftForestBackground variant="landing">
      <MarketingNavbar />

      <main>
        {/* 1. Layered Soft UI Hero */}
        <section
          id="product"
          className="relative overflow-hidden pb-16 pt-14 sm:pb-24 sm:pt-20"
        >
          {/* Decorative edge-positioned raised shapes (strictly non-interactive, never behind text) */}
          <FloatingSurface
            variant="ivory"
            animation="a"
            className="absolute -left-24 top-16 hidden h-64 w-64 rotate-12 rounded-[64px] lg:block"
          />
          <FloatingSurface
            variant="sage"
            animation="b"
            delaySeconds={-8}
            className="absolute -right-28 top-28 hidden h-72 w-72 -rotate-12 rounded-[72px] md:block"
          />
          <SoftArcAccent className="absolute left-1/2 top-4 hidden h-44 w-[680px] -translate-x-1/2 text-forest dark:text-sage md:block" />

          <div className="relative z-10 mx-auto max-w-6xl px-4 sm:px-6">
            <div className="mx-auto max-w-3xl text-center">
              <HeadingReveal>
                <h1 className="text-4xl font-bold leading-[1.1] tracking-[-0.03em] text-ink-900 sm:text-5xl lg:text-[58px]">
                  Recruit Smarter. Hire Better.{" "}
                  <span className="text-forest dark:text-sage">
                    Grow Faster.
                  </span>
                </h1>
              </HeadingReveal>

              <FadeIn delay={0.08}>
                <p className="mx-auto mt-6 max-w-2xl text-[15px] leading-relaxed text-ink-600 sm:text-base">
                  An intelligent recruitment workspace that helps teams discover
                  talent, streamline hiring workflows and make better-informed
                  recruitment decisions — with every consequential decision
                  under human control.
                </p>
              </FadeIn>

              <FadeIn delay={0.14}>
                <div className="mt-9 flex flex-col items-center justify-center gap-3.5 sm:flex-row">
                  <Link
                    href="/register"
                    className="nm-brand-btn inline-flex w-full items-center justify-center gap-2 rounded-btn px-6 py-3 text-sm font-semibold sm:w-auto"
                  >
                    Get Started
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                  <Link
                    href="/#how-it-works"
                    className="nm-raised-sm nm-hover-lift nm-pressed inline-flex w-full items-center justify-center gap-2 rounded-btn px-6 py-3 text-sm font-semibold text-ink-900 hover:bg-hover-surface sm:w-auto"
                  >
                    Explore Platform
                  </Link>
                </div>
                <p className="mt-5 text-xs font-medium text-ink-500">
                  Built for SMBs, HR teams &amp; recruitment agencies · Google
                  OAuth ready · Multi-tenant isolated · Human-in-the-loop
                </p>
              </FadeIn>
            </div>

            {/* Product Preview with subtle ambient lighting halo */}
            <FadeIn delay={0.22} className="relative mt-14 sm:mt-16">
              <AmbientGlow
                tone="sage"
                className="absolute -inset-x-8 -top-10 bottom-8 -z-10 opacity-75"
              />
              <ProductPreview compact />
            </FadeIn>
          </div>
        </section>

        {/* 2. Why SmartHire — Alternate Soft Ivory Band */}
        <section className="nm-band-alt relative border-y border-border/60 py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <ScrollReveal className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                Why SmartHire
              </p>
              <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                Replace scattered hiring admin with a transparent system of
                record
              </h2>
            </ScrollReveal>

            <div className="mt-10 grid gap-6 md:grid-cols-2">
              <ScrollReveal>
                <InsetSurface className="h-full p-7 sm:p-8">
                  <p className="text-xs font-semibold uppercase tracking-wider text-ink-500">
                    Recruitment challenges
                  </p>
                  <ul className="mt-5 space-y-4 text-sm text-ink-600">
                    {[
                      "Resumes buried across email threads, spreadsheets, and local folders.",
                      "Inconsistent evaluation criteria across hiring managers and interviewers.",
                      "Opaque score tools that reject qualified people without showing evidence.",
                      "No reliable audit trail of who moved a candidate or why.",
                    ].map((line) => (
                      <li key={line} className="flex items-start gap-3">
                        <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-ink-400" />
                        <span>{line}</span>
                      </li>
                    ))}
                  </ul>
                </InsetSurface>
              </ScrollReveal>

              <ScrollReveal delay={0.09}>
                <div className="nm-raised h-full rounded-[32px] border-l-4 border-l-forest p-7 dark:border-l-brand-600 sm:p-8">
                  <p className="text-xs font-semibold uppercase tracking-wider text-forest dark:text-sage">
                    The SmartHire workspace
                  </p>
                  <ul className="mt-5 space-y-4 text-sm text-ink-800">
                    {[
                      "One tenant-isolated workspace for jobs, structured requirements, and applicants.",
                      "Clear evidence breakdowns tied directly to candidate resume excerpts.",
                      "Consistent, role-specific interview drafts separated from human feedback.",
                      "Every stage change, draft approval, and AI run recorded in a verifiable audit log.",
                    ].map((line) => (
                      <li key={line} className="flex items-start gap-3">
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-semantic-success" />
                        <span>{line}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </ScrollReveal>
            </div>
          </div>
        </section>

        {/* 3. Core Capabilities (8 Raised Cards with Staggered Reveal) */}
        <section id="features" className="relative overflow-hidden py-16 sm:py-24">
          <AmbientGlow
            tone="soft"
            className="absolute left-1/2 top-0 h-[420px] w-[780px] -translate-x-1/2 opacity-80"
          />
          <div className="relative z-10 mx-auto max-w-6xl px-4 sm:px-6">
            <ScrollReveal className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div className="max-w-2xl">
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                  Core Capabilities
                </p>
                <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                  Built for real recruitment operations — not just chat
                </h2>
              </div>
              <p className="text-xs font-medium text-ink-500">
                All eight modules integrated with live backend workflows.
              </p>
            </ScrollReveal>

            <StaggerContainer className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              {FEATURES.map((feat) => {
                const Icon = feat.icon;
                return (
                  <StaggerItem
                    key={feat.title}
                    className="nm-raised nm-hover-lift rounded-card p-6"
                  >
                    <div className="flex items-center justify-between">
                      <span className="nm-inset flex h-10 w-10 items-center justify-center rounded-icon text-forest dark:text-sage">
                        <Icon className="h-[18px] w-[18px]" />
                      </span>
                      <span className="rounded-full bg-[#EAF3EE] px-2.5 py-0.5 text-[10px] font-semibold text-[#1F6A4B] ring-1 ring-inset ring-[#C6DFD1] dark:bg-[#27835D]/20 dark:text-[#86E0B8] dark:ring-[#27835D]/35">
                        {feat.status}
                      </span>
                    </div>
                    <h3 className="mt-4 text-sm font-semibold text-ink-900">
                      {feat.title}
                    </h3>
                    <p className="mt-1.5 text-xs leading-relaxed text-ink-600">
                      {feat.desc}
                    </p>
                  </StaggerItem>
                );
              })}
            </StaggerContainer>
          </div>
        </section>

        {/* 4. How SmartHire Works */}
        <section
          id="how-it-works"
          className="nm-band-alt relative overflow-hidden border-y border-border/60 py-16 sm:py-24"
        >
          <SoftArcAccent className="absolute -bottom-8 right-0 hidden h-40 w-[520px] rotate-180 text-forest dark:text-sage lg:block" />
          <div className="relative z-10 mx-auto max-w-6xl px-4 sm:px-6">
            <ScrollReveal className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                How It Works
              </p>
              <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                Six structured steps from opening a role to making a decision
              </h2>
            </ScrollReveal>

            <StaggerContainer className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {STEPS.map((item) => (
                <StaggerItem
                  key={item.step}
                  className="nm-raised nm-hover-lift rounded-card p-6"
                >
                  <span className="nm-inset inline-flex h-8 w-10 items-center justify-center rounded-btn font-mono text-xs font-bold text-brass">
                    {item.step}
                  </span>
                  <h3 className="mt-4 text-base font-semibold text-ink-900">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-ink-600">
                    {item.desc}
                  </p>
                </StaggerItem>
              ))}
            </StaggerContainer>
          </div>
        </section>

        {/* 5. AI Workflows (Deeper Layered Soft UI Panel) */}
        <section className="relative overflow-hidden py-16 sm:py-24">
          <FloatingSurface
            variant="sage"
            animation="a"
            delaySeconds={-4}
            className="absolute -left-24 bottom-8 hidden h-56 w-56 rounded-[56px] lg:block"
          />
          <div className="relative z-10 mx-auto max-w-6xl px-4 sm:px-6">
            <InsetSurface className="relative overflow-hidden p-7 sm:p-10 lg:p-12">
              <AmbientGlow
                tone="brass"
                className="absolute -right-16 -top-16 h-64 w-64 opacity-60"
              />
              <div className="relative z-10 grid gap-10 lg:grid-cols-12">
                <ScrollReveal className="lg:col-span-5">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                    <Layers className="h-3.5 w-3.5 text-brass" />
                    Intelligent Workflows
                  </span>
                  <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                    Specialized AI assistance with humans in command
                  </h2>
                  <p className="mt-4 text-sm leading-relaxed text-ink-600">
                    SmartHire routes tasks through a centralized,
                    provider-agnostic LLM layer supporting deterministic mock
                    mode plus Google Gemini, Groq, and NVIDIA NIM configured
                    strictly on the backend.
                  </p>
                  <div className="nm-raised-sm mt-6 rounded-card border-l-[3px] border-l-brass p-5 text-xs leading-relaxed">
                    <p className="font-semibold text-ink-900">
                      Human-in-the-loop commitment
                    </p>
                    <p className="mt-1.5 text-ink-600">
                      AI drafts, extracts, and cites evidence. It never
                      autonomously hires, rejects, hides candidates, or executes
                      unverified SQL.
                    </p>
                  </div>
                </ScrollReveal>

                <StaggerContainer className="space-y-4 lg:col-span-7">
                  {WORKFLOWS.map((wf) => (
                    <StaggerItem
                      key={wf.title}
                      className="nm-raised nm-hover-lift rounded-card p-5"
                    >
                      <h3 className="text-sm font-semibold text-ink-900">
                        {wf.title}
                      </h3>
                      <p className="mt-1.5 text-xs leading-relaxed text-ink-600">
                        {wf.desc}
                      </p>
                    </StaggerItem>
                  ))}
                </StaggerContainer>
              </div>
            </InsetSurface>
          </div>
        </section>

        {/* 6. Product Showcase Section */}
        <section className="relative py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <ScrollReveal className="mb-8 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                  Inside the Workspace
                </p>
                <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                  Designed for calm, focused daily screening
                </h2>
              </div>
              <Link
                href="/jobs"
                className="nm-raised-sm nm-hover-lift nm-pressed inline-flex items-center gap-2 rounded-btn px-4 py-2 text-sm font-semibold text-forest hover:bg-hover-surface dark:text-ivory"
              >
                <Briefcase className="h-4 w-4 text-brass" />
                View live public job board
              </Link>
            </ScrollReveal>
            <ScrollReveal className="relative">
              <AmbientGlow
                tone="ivory"
                className="absolute -inset-x-6 -top-8 bottom-4 -z-10 opacity-75"
              />
              <ProductPreview />
            </ScrollReveal>
          </div>
        </section>

        {/* 7. About, Security & Responsible AI */}
        <section
          id="security"
          className="nm-band-alt border-y border-border/60 py-16 sm:py-24"
        >
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <ScrollReveal className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                About &amp; Responsible AI
              </p>
              <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                Built around candidate privacy and verifiable fairness
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-ink-600">
                We never display unsupported compliance badges. Here are the
                concrete safeguards engineered into SmartHire today:
              </p>
            </ScrollReveal>

            <StaggerContainer className="mt-10 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
              {[
                {
                  icon: Lock,
                  title: "Tenant Isolation & RBAC",
                  desc: "Every query is scoped server-side by verified organization membership and role permissions.",
                },
                {
                  icon: Scale,
                  title: "No Protected Traits",
                  desc: "Schemas exclude age, gender, religion, caste, ethnicity, disability, marital status, and photos.",
                },
                {
                  icon: UserCheck,
                  title: "Mandatory Human Review",
                  desc: "Original AI extraction stays separate from recruiter edits; every stage change is manual.",
                },
                {
                  icon: ShieldCheck,
                  title: "Backend-Only Secrets",
                  desc: "OAuth client secrets, SMTP passwords, and AI keys never touch the browser or client bundles.",
                },
              ].map((card) => (
                <StaggerItem
                  key={card.title}
                  className="nm-raised nm-hover-lift rounded-card p-6"
                >
                  <span className="nm-inset flex h-10 w-10 items-center justify-center rounded-icon text-forest dark:text-sage">
                    <card.icon className="h-[18px] w-[18px]" />
                  </span>
                  <h3 className="mt-4 text-sm font-semibold text-ink-900">
                    {card.title}
                  </h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-ink-600">
                    {card.desc}
                  </p>
                </StaggerItem>
              ))}
            </StaggerContainer>
          </div>
        </section>

        {/* 8. FAQ */}
        <section id="faq" className="relative py-16 sm:py-24">
          <div className="mx-auto max-w-3xl px-4 sm:px-6">
            <ScrollReveal className="mb-10 text-center">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest dark:text-sage">
                FAQ
              </p>
              <h2 className="mt-2 text-2xl font-bold tracking-[-0.025em] text-ink-900 sm:text-3xl">
                Common questions
              </h2>
            </ScrollReveal>
            <ScrollReveal>
              <FaqAccordion />
            </ScrollReveal>
          </div>
        </section>

        {/* 9. Final CTA with Restrained Radial Lighting */}
        <section className="px-4 pb-20 sm:px-6">
          <div className="relative mx-auto max-w-5xl overflow-hidden rounded-[32px] bg-[#102B25] px-6 py-16 text-center text-[#F5F1E8] shadow-raised-lg sm:px-12 sm:py-20">
            <div
              aria-hidden="true"
              className="pointer-events-none absolute -top-24 left-1/2 h-72 w-[640px] -translate-x-1/2 rounded-full"
              style={{
                background:
                  "radial-gradient(circle, rgba(168, 184, 167, 0.16) 0%, transparent 70%)",
              }}
            />
            <ScrollReveal className="relative z-10">
              <h2 className="text-2xl font-bold tracking-[-0.025em] sm:text-4xl">
                Hire Smarter. Grow Faster.
              </h2>
              <p className="mx-auto mt-4 max-w-xl text-sm leading-relaxed text-[#A8B8A7]">
                Create an isolated organization workspace using Google sign-in
                or your work email. Review candidates with evidence and keep
                hiring decisions in your team&apos;s hands.
              </p>
              <div className="mt-8 flex flex-col items-center justify-center gap-3.5 sm:flex-row">
                <Link
                  href="/register"
                  className="inline-flex w-full items-center justify-center gap-2 rounded-btn bg-[#F5F1E8] px-6 py-3 text-sm font-semibold text-[#102B25] shadow-md transition-all duration-150 hover:-translate-y-0.5 hover:bg-white sm:w-auto"
                >
                  Create Free Workspace
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/login"
                  className="inline-flex w-full items-center justify-center rounded-btn border border-white/25 bg-[#173B32] px-6 py-3 text-sm font-semibold text-[#F5F1E8] transition-all duration-150 hover:-translate-y-0.5 hover:bg-white/10 sm:w-auto"
                >
                  Login
                </Link>
              </div>
            </ScrollReveal>
          </div>
        </section>
      </main>

      <MarketingFooter />
    </SoftForestBackground>
  );
}
