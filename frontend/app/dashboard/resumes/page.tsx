import { FileSearch } from "lucide-react";

import { Badge, Card } from "@/components/ui/primitives";

export default function ResumeIntelligencePage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">
          Resume Intelligence
        </h1>
        <Badge tone="amber">Phase 2 Next</Badge>
      </div>
      <Card className="max-w-2xl space-y-4 p-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-brand-700">
          <FileSearch className="h-5 w-5" />
        </div>
        <h2 className="text-base font-semibold text-ink-900">
          PDF / DOCX Parsing &amp; Explainable Evidence Matching
        </h2>
        <p className="text-sm leading-relaxed text-ink-600">
          This module is scheduled immediately after Phase 1 foundation
          verification. It will add secure PDF/DOCX validation, local text
          extraction, LangGraph structured parsing with source provenance, and
          requirement-by-requirement matching (`evidence_found`, `not_found`,
          `needs_verification`) through the provider-agnostic `ai_engine` layer.
        </p>
        <p className="text-xs text-ink-500">
          See docs/AI_AGENT_DESIGN.md and docs/DEVELOPMENT_ROADMAP.md for the
          complete specification.
        </p>
      </Card>
    </div>
  );
}
