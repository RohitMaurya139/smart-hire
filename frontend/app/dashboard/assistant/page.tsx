import { Sparkles } from "lucide-react";

import { Badge, Card } from "@/components/ui/primitives";

export default function AssistantPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">
          AI Assistant
        </h1>
        <Badge tone="neutral">Phase 3 Planned</Badge>
      </div>
      <Card className="max-w-2xl space-y-4 p-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-50 text-emerald-700">
          <Sparkles className="h-5 w-5" />
        </div>
        <h2 className="text-base font-semibold text-ink-900">
          Permission-Checked Recruiter Assistant
        </h2>
        <p className="text-sm leading-relaxed text-ink-600">
          Will provide conversational access to read-only tenant-scoped tools
          first (pipeline summaries, awaiting interviews, analytics narratives),
          with mandatory human confirmation before any write action.
        </p>
      </Card>
    </div>
  );
}
