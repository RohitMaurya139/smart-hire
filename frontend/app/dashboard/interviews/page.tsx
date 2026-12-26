import { CalendarClock } from "lucide-react";

import { Badge, Card } from "@/components/ui/primitives";

export default function InterviewsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <h1 className="text-2xl font-bold tracking-tight text-ink-900">
          Interviews
        </h1>
        <Badge tone="neutral">Phase 3–4 Planned</Badge>
      </div>
      <Card className="max-w-2xl space-y-4 p-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-violet-50 text-violet-700">
          <CalendarClock className="h-5 w-5" />
        </div>
        <h2 className="text-base font-semibold text-ink-900">
          AI Interview Preparation &amp; Timezone-Safe Scheduling
        </h2>
        <p className="text-sm leading-relaxed text-ink-600">
          Will support role-specific technical/behavioral/HR question packs,
          evaluation rubrics, interviewer feedback forms separated from AI
          suggestions, and internal interview scheduling with copyable invite
          text.
        </p>
      </Card>
    </div>
  );
}
