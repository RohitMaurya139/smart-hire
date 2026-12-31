import Link from "next/link";

import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";
import { Card } from "@/components/ui/primitives";

export default function PrivacyPolicyPage() {
  return (
    <div className="min-h-screen bg-soft-forest text-ink-900">
      <MarketingNavbar />
      <main className="mx-auto max-w-3xl px-4 py-14 sm:px-6">
        <Card variant="elevated" className="p-8 sm:p-10">
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Legal
          </p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-ink-900">
            Privacy Policy
          </h1>
          <p className="mt-2 text-xs text-ink-500">
            Last updated: December 27, 2026 · Draft policy for local/MVP use
          </p>

          <div className="mt-8 space-y-6 text-sm leading-relaxed text-ink-600">
            <section>
              <h2 className="text-base font-semibold text-ink-900">
                1. Information We Process
              </h2>
              <p className="mt-2">
                SmartHire processes organization workspace data, recruiter
                account profiles (including verified Google email and display
                name when using Google sign-in), job descriptions, and candidate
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
                any external LLM provider with real candidate resumes, workspace
                administrators must verify provider data-retention terms and
                capture candidate notice and consent.
              </p>
            </section>
            <section>
              <h2 className="text-base font-semibold text-ink-900">
                4. Retention &amp; Erasure
              </h2>
              <p className="mt-2">
                Workspace owners configure retention windows in Settings.
                Deleting a candidate record removes their profile and linked
                applications while logging an anonymized audit event.
              </p>
            </section>
          </div>

          <Link
            href="/"
            className="mt-10 inline-flex text-sm font-semibold text-forest underline decoration-brass underline-offset-4 hover:text-evergreen dark:text-sage dark:hover:text-ivory"
          >
            ← Back to SmartHire
          </Link>
        </Card>
      </main>
      <MarketingFooter />
    </div>
  );
}
