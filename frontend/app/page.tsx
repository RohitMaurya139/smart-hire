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

import { ProductPreview } from "@/components/marketing/dashboard-preview";
import { FaqAccordion } from "@/components/marketing/faq-accordion";
import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";
import {
  FadeIn,
  RevealSection,
  StaggerGroup,
  StaggerItem,
} from "@/components/motion/motion-primitives";

const FEATURES = [
  {
    icon: FileSearch,
    title: "AI Resume Intelligence",
    desc: "Structured PDF & DOCX ingestion with strict file validation and processing status tracking.",
    phase: "Phase 2",
  },
  {
    icon: ClipboardCheck,
    title: "AI Resume Parsing",
    desc: "Extracts education, experience, skills, and projects into validated schemas with source provenance.",
    phase: "Phase 2",
  },
  {
    icon: SearchCheck,
    title: "Explainable Candidate Matching",
    desc: "Requirement-by-requirement evidence excerpts — labeling missing details unknown, never negative.",
    phase: "Phase 2",
  },
  {
    icon: KanbanSquare,
    title: "Recruitment Pipeline",
    desc: "Manual, human-controlled stage progression with reason notes and an append-only audit trail.",
    phase: "Live",
  },
  {
    icon: MessageSquareText,
    title: "AI Interview Assistant",
    desc: "Role-specific technical, behavioral, and HR question drafts with rubrics kept separate from human ratings.",
    phase: "Phase 3",
  },
  {
    icon: Mail,
    title: "Communication Automation",
    desc: "Human-edited confirmations, invites, reminders, and follow-up drafts before anything is sent.",
    phase: "Phase 4",
  },
  {
    icon: BarChart3,
    title: "Recruitment Analytics",
    desc: "Organization-scoped KPIs, funnel breakdowns, active openings, and job pipeline visibility.",
    phase: "Live",
  },
  {
    icon: Sparkles,
    title: "AI Recruiter Assistant",
    desc: "Permission-checked workspace tools starting read-only, requiring human confirmation for any write action.",
    phase: "Phase 3",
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
    desc: "Add candidates manually, publish to your job board, or upload PDF/DOCX resumes securely.",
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
    desc: "Prepare structured questions and collect independent human feedback against job-related rubrics.",
  },
  {
    step: "06",
    title: "Track hiring progress",
    desc: "Move applications manually across pipeline stages with real-time analytics and full audit history.",
  },
];

const WORKFLOWS = [
  {
    title: "Resume Processing Workflow",
    desc: "Validates files, extracts text locally, calls the configured LLM provider with strict Pydantic validation, and flags uncertain fields for human review.",
  },
  {
    title: "Evidence Matching Workflow",
    desc: "Evaluates each structured job requirement independently, computes transparent coverage deterministically in Python, and cites source excerpts.",
  },
  {
    title: "Interview Preparation Workflow",
    desc: "Drafts role-specific questions and evaluation rubrics anchored to the approved job description and open verification areas.",
  },
  {
    title: "Recruiter Assistant Workflow",
    desc: "Runs strictly allowlisted, tenant-scoped tools. Read-only queries run safely; write proposals always require explicit human approval.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#F5F1E8] text-[#172923]">
      <MarketingNavbar />

      <main>
        {/* 1. Deep Evergreen Editorial Hero */}
        <section
          id="product"
          className="border-b border-[#173B32] bg-[#102B25] pb-16 pt-14 text-[#F5F1E8] sm:pb-24 sm:pt-20"
        >
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <div className="mx-auto max-w-3xl text-center">
              <FadeIn>
                <span className="inline-flex items-center gap-2 rounded-full border border-[#B79A62]/40 bg-[#173B32] px-3.5 py-1 text-xs font-medium text-[#F5F1E8]">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#B79A62]" />
                  AI-powered Recruitment &amp; HR Automation Platform
                </span>
              </FadeIn>

              <FadeIn delay={0.06}>
                <h1 className="mt-6 text-4xl font-semibold leading-[1.06] tracking-[-0.03em] text-[#F5F1E8] sm:text-5xl lg:text-[58px]">
                  Hire Smarter. Grow Faster.
                </h1>
              </FadeIn>

              <FadeIn delay={0.12}>
                <p className="mx-auto mt-5 max-w-2xl text-[15px] leading-relaxed text-[#A8B8A7] sm:text-base">
                  SmartHire brings jobs, structured resumes, explainable
                  candidate matching, interview assistance, and hiring pipelines
                  into one calm workspace — keeping every hiring decision under
                  human control.
                </p>
              </FadeIn>

              <FadeIn delay={0.18}>
                <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
                  <Link
                    href="/register"
                    className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-[#F5F1E8] px-5 py-2.5 text-sm font-semibold text-[#102B25] shadow-sm transition-colors hover:bg-white sm:w-auto"
                  >
                    Get Started Free
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                  <Link
                    href="/#how-it-works"
                    className="inline-flex w-full items-center justify-center gap-2 rounded-lg border border-white/20 bg-[#173B32]/60 px-5 py-2.5 text-sm font-medium text-[#F5F1E8] transition-colors hover:bg-[#173B32] sm:w-auto"
                  >
                    See How It Works
                  </Link>
                </div>
                <p className="mt-4 text-xs text-[#A8B8A7]">
                  Built for SMBs, HR teams &amp; recruitment agencies · Google
                  OAuth ready · Zero fake metrics
                </p>
              </FadeIn>
            </div>

            <FadeIn delay={0.24} className="mt-12 sm:mt-16">
              <ProductPreview compact />
            </FadeIn>
          </div>
        </section>

        {/* 2. Problem & Solution (Warm Ivory Canvas) */}
        <section className="py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <RevealSection className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                Why SmartHire
              </p>
              <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                Replace scattered hiring admin with a transparent system of
                record
              </h2>
            </RevealSection>

            <div className="mt-10 grid gap-6 md:grid-cols-2">
              <RevealSection>
                <div className="h-full rounded-2xl border border-[#E1E6DF] bg-white p-6 sm:p-8">
                  <p className="text-xs font-semibold uppercase tracking-wide text-[#63716A]">
                    Traditional recruitment friction
                  </p>
                  <ul className="mt-5 space-y-4 text-sm text-[#63716A]">
                    {[
                      "Resumes buried across email threads, spreadsheets, and local folders.",
                      "Inconsistent evaluation criteria across hiring managers and interviewers.",
                      "Opaque score tools that reject qualified people without showing evidence.",
                      "No reliable audit trail of who moved a candidate or why.",
                    ].map((line) => (
                      <li key={line} className="flex items-start gap-3">
                        <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-[#89948D]" />
                        <span>{line}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </RevealSection>

              <RevealSection delay={0.08}>
                <div className="h-full rounded-2xl border border-[#173B32]/25 bg-[#EAF0E9] p-6 sm:p-8">
                  <p className="text-xs font-semibold uppercase tracking-wide text-[#173B32]">
                    The SmartHire workspace
                  </p>
                  <ul className="mt-5 space-y-4 text-sm text-[#172923]">
                    {[
                      "One tenant-isolated workspace for jobs, structured requirements, and applicants.",
                      "Clear evidence breakdowns tied directly to candidate resume excerpts.",
                      "Consistent, role-specific interview drafts separated from human feedback.",
                      "Every stage change and AI invocation recorded in a verifiable audit log.",
                    ].map((line) => (
                      <li key={line} className="flex items-start gap-3">
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#27835D]" />
                        <span>{line}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </RevealSection>
            </div>
          </div>
        </section>

        {/* 3. Capabilities (8 Features) */}
        <section
          id="features"
          className="border-y border-[#E1E6DF] bg-white py-16 sm:py-24"
        >
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <RevealSection className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div className="max-w-2xl">
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                  Capabilities
                </p>
                <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                  Built for real recruitment operations — not just chat
                </h2>
              </div>
              <p className="text-xs text-[#63716A]">
                Labels honestly reflect current implementation phase.
              </p>
            </RevealSection>

            <StaggerGroup className="mt-10 grid gap-px overflow-hidden rounded-2xl border border-[#E1E6DF] bg-[#E1E6DF] sm:grid-cols-2 lg:grid-cols-4">
              {FEATURES.map((feat) => {
                const Icon = feat.icon;
                const isLive = feat.phase === "Live";
                return (
                  <StaggerItem key={feat.title} className="bg-white p-6">
                    <div className="flex items-center justify-between">
                      <span className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#E1E6DF] bg-[#EAF0E9] text-[#173B32]">
                        <Icon className="h-4 w-4" />
                      </span>
                      <span
                        className={
                          isLive
                            ? "rounded-full bg-[#EAF3EE] px-2.5 py-0.5 text-[10px] font-semibold text-[#1F6A4B] ring-1 ring-inset ring-[#C6DFD1]"
                            : "rounded-full bg-[#EDF2EC] px-2.5 py-0.5 text-[10px] font-medium text-[#63716A]"
                        }
                      >
                        {feat.phase}
                      </span>
                    </div>
                    <h3 className="mt-4 text-sm font-semibold text-[#172923]">
                      {feat.title}
                    </h3>
                    <p className="mt-1.5 text-xs leading-relaxed text-[#63716A]">
                      {feat.desc}
                    </p>
                  </StaggerItem>
                );
              })}
            </StaggerGroup>
          </div>
        </section>

        {/* 4. How It Works */}
        <section id="how-it-works" className="py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <RevealSection className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                How It Works
              </p>
              <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                Six structured steps from opening a role to making a decision
              </h2>
            </RevealSection>

            <StaggerGroup className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {STEPS.map((item) => (
                <StaggerItem
                  key={item.step}
                  className="rounded-xl border border-[#E1E6DF] bg-white p-6"
                >
                  <span className="font-mono text-xs font-semibold text-[#B79A62]">
                    {item.step}
                  </span>
                  <h3 className="mt-2 text-sm font-semibold text-[#172923]">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-[#63716A]">
                    {item.desc}
                  </p>
                </StaggerItem>
              ))}
            </StaggerGroup>
          </div>
        </section>

        {/* 5. AI-Powered Recruitment & Human-in-the-Loop */}
        <section className="border-y border-[#E1E6DF] bg-white py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <div className="grid gap-12 lg:grid-cols-12">
              <RevealSection className="lg:col-span-5">
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                  <Layers className="h-3.5 w-3.5 text-[#B79A62]" />
                  Intelligent Workflows
                </span>
                <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                  Specialized AI assistance with humans in command
                </h2>
                <p className="mt-4 text-sm leading-relaxed text-[#63716A]">
                  Instead of a single opaque chatbot, SmartHire routes tasks
                  through a centralized, provider-agnostic LLM layer supporting
                  deterministic mock mode plus optional free-tier models from
                  Google Gemini, Groq, and NVIDIA NIM.
                </p>
                <div className="mt-6 rounded-xl border border-[#B79A62]/35 bg-[#F5F1E8] p-4 text-xs leading-relaxed text-[#172923]">
                  <p className="font-semibold text-[#102B25]">
                    Human-in-the-loop commitment
                  </p>
                  <p className="mt-1 text-[#63716A]">
                    AI drafts, extracts, and cites evidence. It never
                    autonomously hires, rejects, hides candidates, or executes
                    unverified SQL.
                  </p>
                </div>
              </RevealSection>

              <StaggerGroup className="space-y-3 lg:col-span-7">
                {WORKFLOWS.map((wf) => (
                  <StaggerItem
                    key={wf.title}
                    className="rounded-xl border border-[#E1E6DF] bg-[#EAF0E9]/45 p-5"
                  >
                    <h3 className="text-sm font-semibold text-[#172923]">
                      {wf.title}
                    </h3>
                    <p className="mt-1.5 text-xs leading-relaxed text-[#63716A]">
                      {wf.desc}
                    </p>
                  </StaggerItem>
                ))}
              </StaggerGroup>
            </div>
          </div>
        </section>

        {/* 6. Product Preview Band */}
        <section className="py-16 sm:py-24">
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <RevealSection className="mb-8 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                  Inside the Workspace
                </p>
                <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                  Designed for fast daily screening and review
                </h2>
              </div>
              <Link
                href="/jobs"
                className="inline-flex items-center gap-1.5 text-sm font-medium text-[#173B32] hover:text-[#102B25]"
              >
                <Briefcase className="h-4 w-4 text-[#B79A62]" />
                View live public job board
              </Link>
            </RevealSection>
            <RevealSection>
              <ProductPreview />
            </RevealSection>
          </div>
        </section>

        {/* 7. Security & Responsible AI */}
        <section
          id="security"
          className="border-y border-[#E1E6DF] bg-white py-16 sm:py-24"
        >
          <div className="mx-auto max-w-6xl px-4 sm:px-6">
            <RevealSection className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                Security &amp; Responsible AI
              </p>
              <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                Built around candidate privacy and verifiable fairness
              </h2>
              <p className="mt-3 text-sm leading-relaxed text-[#63716A]">
                We never display unsupported compliance badges. Here are the
                concrete safeguards engineered into SmartHire today:
              </p>
            </RevealSection>

            <StaggerGroup className="mt-10 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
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
                  desc: "OAuth client secrets and AI provider keys never touch the browser or client bundles.",
                },
              ].map((card) => (
                <StaggerItem
                  key={card.title}
                  className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/60 p-5"
                >
                  <card.icon className="h-5 w-5 text-[#173B32]" />
                  <h3 className="mt-3 text-sm font-semibold text-[#172923]">
                    {card.title}
                  </h3>
                  <p className="mt-1.5 text-xs leading-relaxed text-[#63716A]">
                    {card.desc}
                  </p>
                </StaggerItem>
              ))}
            </StaggerGroup>
          </div>
        </section>

        {/* 8. FAQ */}
        <section id="faq" className="py-16 sm:py-24">
          <div className="mx-auto max-w-3xl px-4 sm:px-6">
            <RevealSection className="mb-8 text-center">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#173B32]">
                FAQ
              </p>
              <h2 className="mt-2 text-2xl font-semibold tracking-[-0.025em] text-[#102B25] sm:text-3xl">
                Common questions
              </h2>
            </RevealSection>
            <RevealSection>
              <FaqAccordion />
            </RevealSection>
          </div>
        </section>

        {/* 9. Final CTA */}
        <section className="border-t border-[#173B32] bg-[#173B32] py-16 text-[#F5F1E8] sm:py-20">
          <div className="mx-auto max-w-4xl px-4 text-center sm:px-6">
            <RevealSection>
              <h2 className="text-2xl font-semibold tracking-[-0.025em] sm:text-4xl">
                Hire Smarter. Grow Faster.
              </h2>
              <p className="mx-auto mt-4 max-w-xl text-sm leading-relaxed text-[#A8B8A7]">
                Create an isolated organization workspace using Google sign-in
                or your work email. Review candidates with evidence and keep
                hiring decisions in your team&apos;s hands.
              </p>
              <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
                <Link
                  href="/register"
                  className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-[#F5F1E8] px-5 py-2.5 text-sm font-semibold text-[#102B25] shadow-sm transition-colors hover:bg-white sm:w-auto"
                >
                  Create Free Workspace
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  href="/login"
                  className="inline-flex w-full items-center justify-center rounded-lg border border-white/25 px-5 py-2.5 text-sm font-medium text-[#F5F1E8] transition-colors hover:bg-[#102B25] sm:w-auto"
                >
                  Sign In
                </Link>
              </div>
            </RevealSection>
          </div>
        </section>
      </main>

      <MarketingFooter />
    </div>
  );
}
