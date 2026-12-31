import Link from "next/link";

import { BrandLogo } from "@/components/ui/brand-logo";

export function MarketingFooter() {
  return (
    <footer className="border-t border-white/[0.08] bg-[#102B25] text-[#F5F1E8]">
      <div className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
        <div className="grid gap-10 md:grid-cols-4">
          <div className="space-y-3.5 md:col-span-2">
            <div className="logo-plate inline-flex rounded-input px-3.5 py-2 shadow-sm">
              <BrandLogo variant="lockup" size="sm" />
            </div>
            <p className="max-w-sm text-sm leading-relaxed text-[#A8B8A7]">
              An intelligent recruitment workspace built for SMBs, HR teams, and
              recruitment agencies — uniting structured pipelines, explainable
              matching, and human-led decisions.
            </p>
          </div>

          <div className="space-y-2.5 text-sm">
            <p className="font-semibold text-[#F5F1E8]">Product</p>
            <ul className="space-y-2 text-[#A8B8A7]">
              <li>
                <Link href="/#features" className="transition-colors hover:text-[#F5F1E8]">
                  Features
                </Link>
              </li>
              <li>
                <Link href="/#how-it-works" className="transition-colors hover:text-[#F5F1E8]">
                  How It Works
                </Link>
              </li>
              <li>
                <Link href="/#security" className="transition-colors hover:text-[#F5F1E8]">
                  About &amp; Responsible AI
                </Link>
              </li>
              <li>
                <Link href="/jobs" className="transition-colors hover:text-[#F5F1E8]">
                  Public Job Board
                </Link>
              </li>
            </ul>
          </div>

          <div className="space-y-2.5 text-sm">
            <p className="font-semibold text-[#F5F1E8]">Legal &amp; Access</p>
            <ul className="space-y-2 text-[#A8B8A7]">
              <li>
                <Link href="/privacy" className="transition-colors hover:text-[#F5F1E8]">
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link href="/terms" className="transition-colors hover:text-[#F5F1E8]">
                  Terms &amp; Conditions
                </Link>
              </li>
              <li>
                <Link href="/login" className="transition-colors hover:text-[#F5F1E8]">
                  Login
                </Link>
              </li>
              <li>
                <Link href="/register" className="transition-colors hover:text-[#F5F1E8]">
                  Create Workspace
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-start justify-between gap-3 border-t border-white/10 pt-6 text-xs text-[#89948D] sm:flex-row sm:items-center">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
            <p>© {new Date().getFullYear()} SmartHire. All rights reserved.</p>
            <span aria-hidden="true" className="text-white/20">
              ·
            </span>
            <p>
              Built by{" "}
              <a
                href="https://rohit-portfolio-delta-roan.vercel.app/"
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-[#F5F1E8] underline decoration-[#B79A62]/70 underline-offset-4 transition-colors hover:text-[#B79A62]"
              >
                Rohit Maurya
              </a>
            </p>
          </div>
          <p>
            Previews use synthetic candidate data only. Decisions always remain
            under human control.
          </p>
        </div>
      </div>
    </footer>
  );
}
