"use client";

import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronDown } from "lucide-react";

import { cn } from "@/lib/utils";

const FAQ_ITEMS = [
  {
    q: "Does SmartHire automatically reject or hire candidates?",
    a: "No. SmartHire is strictly human-in-the-loop decision-support software. AI assists with structuring resumes, citing job-related evidence, and drafting interview guides — every shortlist, interview decision, offer, and rejection is made by a human recruiter and audit-logged.",
  },
  {
    q: "How does SmartHire handle missing information on a resume?",
    a: "Missing information is labeled 'not found in resume' or 'unknown', never treated as proof that a candidate lacks a skill. Recruiters verify details during interviews and can override any AI-extracted field.",
  },
  {
    q: "Does SmartHire use age, gender, caste, religion, or photos when matching?",
    a: "No. Protected characteristics and proxies are excluded from database matching schemas, prompts, and scoring logic. Matching focuses solely on structured, job-related requirements defined by your team.",
  },
  {
    q: "Is candidate data isolated between organizations?",
    a: "Yes. Every tenant-owned record carries a mandatory organization_id verified server-side against active membership on every protected request. Automated tests verify that one workspace cannot access another workspace's jobs, candidates, applications, or AI logs.",
  },
  {
    q: "Which AI providers does SmartHire support?",
    a: "SmartHire uses a centralized, provider-agnostic multi-LLM router supporting a zero-cost deterministic mock mode for local dev and testing, plus optional APIs from Google Gemini, Groq, and NVIDIA NIM configured strictly on the backend.",
  },
  {
    q: "How does Google sign-in work?",
    a: "SmartHire implements Google OAuth 2.0 Authorization Code flow directly on the backend with CSRF state protection and verified email checks. SmartHire never collects or stores your Google password.",
  },
];

export function FaqAccordion() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <div className="space-y-3">
      {FAQ_ITEMS.map((item, idx) => {
        const isOpen = openIndex === idx;
        return (
          <div
            key={item.q}
            className={cn(
              "overflow-hidden rounded-card transition-all duration-200",
              isOpen ? "nm-raised" : "nm-raised-sm"
            )}
          >
            <button
              type="button"
              aria-expanded={isOpen}
              onClick={() => setOpenIndex(isOpen ? null : idx)}
              className="flex w-full items-center justify-between gap-4 px-6 py-4 text-left text-sm font-semibold text-ink-900 transition-colors hover:text-forest dark:hover:text-ivory"
            >
              <span>{item.q}</span>
              <span
                className={cn(
                  "flex h-7 w-7 shrink-0 items-center justify-center rounded-btn transition-all duration-200",
                  isOpen
                    ? "nm-inset text-forest dark:text-sage"
                    : "nm-soft text-ink-500"
                )}
              >
                <ChevronDown
                  className={cn(
                    "h-4 w-4 transition-transform duration-200",
                    isOpen && "rotate-180"
                  )}
                />
              </span>
            </button>
            <AnimatePresence initial={false}>
              {isOpen && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
                  className="overflow-hidden"
                >
                  <p className="border-t border-border/60 px-6 pb-5 pt-3.5 text-sm leading-relaxed text-ink-600">
                    {item.a}
                  </p>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        );
      })}
    </div>
  );
}
