import Link from "next/link";

import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";
import { Card } from "@/components/ui/primitives";

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-soft-forest text-ink-900">
      <MarketingNavbar />
      <main className="mx-auto max-w-3xl px-4 py-14 sm:px-6">
        <Card variant="elevated" className="p-8 sm:p-10">
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Legal
          </p>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-ink-900">
            Terms &amp; Conditions
          </h1>
          <p className="mt-2 text-xs text-ink-500">
            Last updated: December 27, 2026 · Draft terms for local/MVP use
          </p>

          <div className="mt-8 space-y-6 text-sm leading-relaxed text-ink-600">
            <section>
              <h2 className="text-base font-semibold text-ink-900">
                1. Decision-Support Software
              </h2>
              <p className="mt-2">
                SmartHire provides recruitment workflow tools and AI-assisted
                drafts/evidence summaries. Your organization remains solely
                responsible for reviewing candidate information and making all
                hiring, shortlisting, offer, and rejection decisions.
              </p>
            </section>
            <section>
              <h2 className="text-base font-semibold text-ink-900">
                2. Acceptable Use &amp; Account Security
              </h2>
              <p className="mt-2">
                Users must access only authorized organization workspaces,
                obtain appropriate candidate consent before uploading personal
                resumes, and refrain from entering unauthorized third-party data
                or attempting to bypass access controls.
              </p>
            </section>
            <section>
              <h2 className="text-base font-semibold text-ink-900">
                3. Service Availability
              </h2>
              <p className="mt-2">
                External AI providers and email gateways may enforce dynamic
                rate limits or outages outside SmartHire&apos;s control; the
                platform surfaces failures explicitly and supports human
                fallback workflows.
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
