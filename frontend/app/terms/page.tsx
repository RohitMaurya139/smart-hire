import Link from "next/link";

import { MarketingFooter } from "@/components/marketing/footer";
import { MarketingNavbar } from "@/components/marketing/navbar";

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-[#F5F1E8] text-[#172923]">
      <MarketingNavbar />
      <main className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
        <h1 className="text-3xl font-semibold tracking-tight text-ink-900">
          Terms &amp; Conditions
        </h1>
        <p className="mt-2 text-xs text-ink-500">
          Last updated: December 27, 2026 · Draft terms for local/MVP use
        </p>

        <div className="mt-8 space-y-6 text-sm leading-relaxed text-ink-700">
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
              Users must access only authorized organization workspaces, obtain
              appropriate candidate consent before uploading personal resumes,
              and refrain from entering unauthorized third-party data or
              attempting to bypass access controls.
            </p>
          </section>
          <section>
            <h2 className="text-base font-semibold text-ink-900">
              3. Service Availability (MVP Stage)
            </h2>
            <p className="mt-2">
              SmartHire is currently in incremental MVP development. Planned
              features are labeled by phase and external free-tier AI providers
              may enforce dynamic rate limits or outages outside our control.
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
