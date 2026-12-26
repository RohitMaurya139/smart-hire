import Link from "next/link";

import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";

export default function PrivacyPolicyPage() {
  return (
    <div className="min-h-screen bg-[#F5F1E8] text-[#172923]">
      <MarketingNavbar />
      <main className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
        <h1 className="text-3xl font-semibold tracking-tight text-ink-900">
          Privacy Policy
        </h1>
        <p className="mt-2 text-xs text-ink-500">
          Last updated: December 27, 2026 · Draft policy for local/MVP use
        </p>

        <div className="mt-8 space-y-6 text-sm leading-relaxed text-ink-700">
          <section>
            <h2 className="text-base font-semibold text-ink-900">
              1. Information We Process
            </h2>
            <p className="mt-2">
              SmartHire processes organization workspace data, recruiter
              account profiles (including verified Google email and display name
              when using Google sign-in), job descriptions, and candidate
              application records submitted inside each tenant workspace.
            </p>
          </section>
          <section>
            <h2 className="text-base font-semibold text-ink-900">
              2. Tenant Isolation &amp; Data Minimization
            </h2>
            <p className="mt-2">
              Every organization&apos;s recruitment data is scoped by
              organization ID and restricted by role-based access control.
              SmartHire explicitly excludes protected characteristics (age,
              gender, religion, caste, ethnicity, disability, marital status,
              and photographs) from matching and scoring schemas.
            </p>
          </section>
          <section>
            <h2 className="text-base font-semibold text-ink-900">
              3. AI Processing &amp; Development Data Notice
            </h2>
            <p className="mt-2">
              During development, SmartHire runs in deterministic mock mode by
              default using synthetic candidate profiles only. Before enabling
              any external free-tier LLM provider with real candidate resumes,
              workspace administrators must verify provider data-retention terms
              and capture candidate notice and consent.
            </p>
          </section>
          <section>
            <h2 className="text-base font-semibold text-ink-900">
              4. Retention &amp; Erasure
            </h2>
            <p className="mt-2">
              Workspace owners configure retention windows in Settings. Deleting
              a candidate record removes their profile and linked applications
              while logging an anonymized audit event.
            </p>
          </section>
        </div>

        <Link
          href="/"
          className="mt-10 inline-block text-sm font-medium text-brand-600 hover:text-brand-700"
        >
          ← Back to SmartHire
        </Link>
      </main>
      <MarketingFooter />
    </div>
  );
}
