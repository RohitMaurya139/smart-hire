"use client";

import React, { useState } from "react";
import { FileEdit, Send, ShieldAlert, Sparkles } from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  Field,
  Input,
  Textarea,
} from "@/components/ui/primitives";
import { ApiError, apiRequest } from "@/lib/api";
import { cn } from "@/lib/utils";

interface AgentStep {
  node: string;
  tool: string;
  summary: string;
}

interface ChatTurn {
  role: "user" | "assistant";
  text: string;
  tools?: string[];
  agentSteps?: AgentStep[];
  graphEngine?: string;
  provider?: string;
  model?: string;
  requiresConfirmation?: boolean;
}

interface DraftJDResult {
  title: string;
  description: string;
  responsibilities: string;
  qualifications: string;
  requirements: Array<{ label: string; importance: string; weight: number }>;
  inclusive_language_notes: string[];
  provider: string;
  model: string;
}

export default function AssistantPage() {
  const [tab, setTab] = useState<"chat" | "jd">("chat");
  const [input, setInput] = useState("");
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // JD Draft state
  const [jdTitle, setJdTitle] = useState("");
  const [jdNotes, setJdNotes] = useState("");
  const [jdSkills, setJdSkills] = useState("");
  const [jdResult, setJdResult] = useState<DraftJDResult | null>(null);

  const sendPrompt = async (promptText: string) => {
    const clean = promptText.trim();
    if (!clean) return;
    setTurns((prev) => [...prev, { role: "user", text: clean }]);
    setInput("");
    setBusy(true);
    setError(null);
    try {
      const res = await apiRequest<{
        reply: string;
        tools_used: string[];
        agent_steps: AgentStep[];
        graph_engine: string;
        provider: string;
        model: string;
        requires_confirmation: boolean;
      }>("/assistant/chat", { method: "POST", body: { message: clean } });
      setTurns((prev) => [
        ...prev,
        {
          role: "assistant",
          text: res.reply,
          tools: res.tools_used,
          agentSteps: res.agent_steps,
          graphEngine: res.graph_engine,
          provider: res.provider,
          model: res.model,
          requiresConfirmation: res.requires_confirmation,
        },
      ]);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Assistant request failed."
      );
    } finally {
      setBusy(false);
    }
  };

  const handleDraftJD = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!jdTitle.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const res = await apiRequest<DraftJDResult>("/assistant/draft-job", {
        method: "POST",
        body: {
          title: jdTitle,
          notes: jdNotes,
          skills_hint: jdSkills
            .split(",")
            .map((s) => s.trim())
            .filter(Boolean),
        },
      });
      setJdResult(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "JD drafting failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.14em] text-forest dark:text-sage">
            Contextual Intelligence
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-ink-900 sm:text-3xl">
            AI Assistant &amp; JD Studio
          </h1>
          <p className="mt-1 text-sm text-ink-600">
            Permission-checked, read-only workspace tools first — write actions
            always require explicit human confirmation.
          </p>
        </div>
        <div className="nm-inset inline-flex rounded-input p-1">
          <button
            type="button"
            onClick={() => setTab("chat")}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-btn px-3.5 py-2 text-xs font-semibold transition-all",
              tab === "chat"
                ? "nm-brand-btn"
                : "text-ink-600 hover:text-ink-900"
            )}
          >
            <Sparkles className="h-3.5 w-3.5" /> Recruiter Assistant
          </button>
          <button
            type="button"
            onClick={() => setTab("jd")}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-btn px-3.5 py-2 text-xs font-semibold transition-all",
              tab === "jd"
                ? "nm-brand-btn"
                : "text-ink-600 hover:text-ink-900"
            )}
          >
            <FileEdit className="h-3.5 w-3.5" /> JD Draft Studio
          </button>
        </div>
      </div>

      {error && <Alert tone="error" message={error} />}

      {tab === "chat" ? (
        <Card variant="elevated" className="flex min-h-[460px] flex-col p-6">
          <div className="mb-5 flex flex-wrap gap-2">
            {[
              "Prepare interview questions and invite drafts for top 2 Python applicants",
              "Find candidates matching React or FastAPI",
              "Summarize our hiring pipeline",
              "How many scheduled interviews do we have?",
            ].map((chip) => (
              <button
                key={chip}
                type="button"
                onClick={() => void sendPrompt(chip)}
                className="nm-raised-sm nm-pressed rounded-full px-3.5 py-1.5 text-xs font-medium text-forest transition-all hover:bg-hover-surface dark:text-sage"
              >
                {chip}
              </button>
            ))}
          </div>

          <div className="nm-inset flex-1 space-y-4 overflow-y-auto rounded-card p-5">
            {turns.length === 0 ? (
              <p className="py-16 text-center text-sm text-ink-500">
                Ask about your organization&apos;s jobs, candidates, pipeline
                stages, or interviews. Never runs raw SQL.
              </p>
            ) : (
              turns.map((turn, idx) => (
                <div
                  key={idx}
                  className={cn(
                    "rounded-card p-4 text-sm",
                    turn.role === "user"
                      ? "ml-auto max-w-xl bg-forest text-ivory shadow-raised-sm dark:bg-brand-600 dark:text-evergreen"
                      : "nm-raised-sm max-w-2xl border-l-[3px] border-l-brass text-ink-900"
                  )}
                >
                  <p className="whitespace-pre-wrap leading-relaxed">
                    {turn.text}
                  </p>
                  {turn.role === "assistant" && (
                    <div className="mt-3 flex flex-wrap items-center gap-1.5 text-[10px]">
                      {turn.requiresConfirmation && (
                        <Badge tone="amber" className="gap-1">
                          <ShieldAlert className="h-3 w-3" /> Human confirmation
                          required
                        </Badge>
                      )}
                      {turn.provider && (
                        <Badge tone="purple">
                          {turn.provider} · {turn.model}
                        </Badge>
                      )}
                      {turn.tools?.map((t) => (
                        <span
                          key={t}
                          className="rounded-md border border-border bg-soft-surface px-2 py-0.5 font-mono text-ink-600"
                        >
                          {t}
                        </span>
                      ))}
                    </div>
                  )}
                  {turn.role === "assistant" &&
                    turn.agentSteps &&
                    turn.agentSteps.length > 0 && (
                      <div className="nm-inset mt-3 rounded-input p-3 text-[11px]">
                        <p className="mb-1.5 font-bold uppercase tracking-wide text-ink-500">
                          LangGraph Execution Trace ({turn.agentSteps.length}{" "}
                          steps)
                        </p>
                        <ol className="space-y-1 text-ink-800">
                          {turn.agentSteps.map((st, sIdx) => (
                            <li key={`${st.node}-${sIdx}`}>
                              <span className="font-mono font-semibold text-forest dark:text-sage">
                                {sIdx + 1}. {st.node}
                              </span>{" "}
                              <span className="text-ink-600">
                                — {st.summary}
                              </span>
                            </li>
                          ))}
                        </ol>
                      </div>
                    )}
                </div>
              ))
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              void sendPrompt(input);
            }}
            className="mt-4 flex gap-3"
          >
            <Input
              placeholder="Ask about your workspace pipeline or active openings..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
            />
            <Button type="submit" loading={busy} disabled={!input.trim()}>
              <Send className="h-4 w-4" /> Send
            </Button>
          </form>
        </Card>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card className="p-6">
            <h2 className="mb-4 text-base font-semibold text-ink-900">
              Draft Inclusive Job Description
            </h2>
            <form onSubmit={(e) => void handleDraftJD(e)} className="space-y-4">
              <Field label="Job title" required>
                <Input
                  required
                  placeholder="Senior Backend Engineer"
                  value={jdTitle}
                  onChange={(e) => setJdTitle(e.target.value)}
                />
              </Field>
              <Field label="Skills hint (comma-separated)">
                <Input
                  placeholder="Python, FastAPI, PostgreSQL, Docker"
                  value={jdSkills}
                  onChange={(e) => setJdSkills(e.target.value)}
                />
              </Field>
              <Field label="Role notes / goals">
                <Textarea
                  rows={4}
                  placeholder="Team scope, key projects, collaboration expectations..."
                  value={jdNotes}
                  onChange={(e) => setJdNotes(e.target.value)}
                />
              </Field>
              <Button type="submit" loading={busy} className="w-full">
                Generate Editable Draft
              </Button>
            </form>
          </Card>

          <Card variant="ai" className="space-y-4 p-6">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-ink-900">
                Draft Preview (Never Auto-Published)
              </h2>
              {jdResult && (
                <Badge tone="purple">
                  {jdResult.provider} · {jdResult.model}
                </Badge>
              )}
            </div>
            {!jdResult ? (
              <div className="nm-inset rounded-card p-10 text-center text-sm text-ink-500">
                Enter a role title to draft structured requirements and an
                inclusive-language review.
              </div>
            ) : (
              <div className="space-y-4 text-xs">
                <div>
                  <p className="font-bold uppercase tracking-wide text-ink-500">
                    Description
                  </p>
                  <p className="mt-1.5 leading-relaxed text-ink-800">
                    {jdResult.description}
                  </p>
                </div>
                <div>
                  <p className="font-bold uppercase tracking-wide text-ink-500">
                    Responsibilities
                  </p>
                  <pre className="mt-1.5 whitespace-pre-wrap font-sans leading-relaxed text-ink-800">
                    {jdResult.responsibilities}
                  </pre>
                </div>
                <div>
                  <p className="font-bold uppercase tracking-wide text-ink-500">
                    Structured Requirements
                  </p>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {jdResult.requirements.map((r) => (
                      <Badge
                        key={r.label}
                        tone={r.importance === "required" ? "blue" : "neutral"}
                      >
                        {r.label} (wt {r.weight})
                      </Badge>
                    ))}
                  </div>
                </div>
                <div className="rounded-input border border-[#ECD9B4] bg-[#FBF4E7] p-3.5 text-[#9A6A22] dark:border-[#A96D20]/40 dark:bg-[#A96D20]/15 dark:text-[#F4CA81]">
                  <p className="font-semibold">Inclusive-Language Check</p>
                  <ul className="mt-1.5 list-disc space-y-0.5 pl-4">
                    {jdResult.inclusive_language_notes.map((n) => (
                      <li key={n}>{n}</li>
                    ))}
                  </ul>
                </div>
              </div>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}
