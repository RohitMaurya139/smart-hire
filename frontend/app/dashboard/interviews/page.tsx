"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  CalendarClock,
  CheckCircle2,
  ClipboardList,
  Copy,
  Mail,
  Plus,
  Sparkles,
  X,
} from "lucide-react";

import {
  Alert,
  Badge,
  Button,
  Card,
  EmptyState,
  Field,
  Input,
  PageLoader,
  Select,
  Textarea,
  statusBadgeTone,
} from "@/components/ui/primitives";
import { ApiError, apiRequest } from "@/lib/api";
import { formatLabel } from "@/lib/utils";
import type { ApplicationItem, PaginatedResponse } from "@/types/api";

interface QuestionItem {
  id: string;
  category: string;
  difficulty: string;
  question_text: string;
  expected_concepts: string;
  rubric_guidance: string;
  source_origin: string;
  is_approved: boolean;
}

interface FeedbackItem {
  id: string;
  strengths: string;
  concerns: string;
  recommendation: string;
  raw_notes: string;
  submitted_at: string;
}

interface InterviewItem {
  id: string;
  application_id: string;
  job_title: string;
  candidate_name: string;
  round_name: string;
  interview_type: string;
  scheduled_start: string | null;
  duration_minutes: number;
  timezone: string;
  meeting_location: string | null;
  status: string;
  invitation_draft: string | null;
  questions: QuestionItem[];
  feedback_entries: FeedbackItem[];
}

export default function InterviewsPage() {
  const [interviews, setInterviews] = useState<InterviewItem[]>([]);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [selected, setSelected] = useState<InterviewItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  const [appId, setAppId] = useState("");
  const [roundName, setRoundName] = useState("Technical Round 1");
  const [intType, setIntType] = useState("technical");
  const [scheduledStart, setScheduledStart] = useState("");
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [duration, setDuration] = useState("45");
  const [location, setLocation] = useState("");

  const [editStart, setEditStart] = useState("");
  const [editLocation, setEditLocation] = useState("");
  const [editStatus, setEditStatus] = useState("scheduled");

  const [fbStrengths, setFbStrengths] = useState("");
  const [fbConcerns, setFbConcerns] = useState("");
  const [fbRec, setFbRec] = useState("advance");
  const [fbNotes, setFbNotes] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [intRes, appRes] = await Promise.all([
        apiRequest<InterviewItem[]>("/interviews"),
        apiRequest<PaginatedResponse<ApplicationItem>>("/applications?page_size=100"),
      ]);
      setInterviews(intRes);
      setApplications(appRes.items);
      if (intRes.length > 0 && selected) {
        const refreshed = intRes.find((i) => i.id === selected.id) ?? null;
        setSelected(refreshed);
      }
      setError(null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load interviews.");
    } finally {
      setLoading(false);
    }
  }, [selected]);

  useEffect(() => {
    void loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!appId) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const created = await apiRequest<InterviewItem>("/interviews", {
        method: "POST",
        body: {
          application_id: appId,
          round_name: roundName,
          interview_type: intType,
          scheduled_start: scheduledStart ? new Date(scheduledStart).toISOString() : null,
          duration_minutes: Number(duration),
          timezone,
          meeting_location: location || null,
        },
      });
      setInterviews((prev) => [created, ...prev]);
      setSelected(created);
      setEditStart(created.scheduled_start ? created.scheduled_start.slice(0, 16) : "");
      setEditLocation(created.meeting_location ?? "");
      setEditStatus(created.status);
      setScheduledStart("");
      setShowCreate(false);
      setFeedback("Interview scheduled with editable invite draft.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to schedule interview.");
    } finally {
      setBusy(false);
    }
  };

  const handleGenerateQuestions = async () => {
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<InterviewItem>(
        `/interviews/${selected.id}/generate-questions`,
        { method: "POST", body: { difficulty: "medium", count: 4 } }
      );
      setSelected(updated);
      setInterviews((prev) => prev.map((i) => (i.id === updated.id ? updated : i)));
      setFeedback("Draft AI interview questions generated — review & approve before use.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Question generation failed.");
    } finally {
      setBusy(false);
    }
  };

  const handleApprove = async (q: QuestionItem) => {
    if (!selected) return;
    try {
      const updated = await apiRequest<InterviewItem>(
        `/interviews/${selected.id}/questions/${q.id}`,
        { method: "PATCH", body: { is_approved: !q.is_approved } }
      );
      setSelected(updated);
      setInterviews((prev) => prev.map((i) => (i.id === updated.id ? updated : i)));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Update failed.");
    }
  };

  const handleFeedback = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<InterviewItem>(
        `/interviews/${selected.id}/feedback`,
        {
          method: "POST",
          body: {
            strengths: fbStrengths,
            concerns: fbConcerns,
            recommendation: fbRec,
            raw_notes: fbNotes,
          },
        }
      );
      setSelected(updated);
      setInterviews((prev) => prev.map((i) => (i.id === updated.id ? updated : i)));
      setFbStrengths("");
      setFbConcerns("");
      setFbNotes("");
      setFeedback("Human interviewer feedback recorded.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to save feedback.");
    } finally {
      setBusy(false);
    }
  };

  const copyInvite = async () => {
    if (!selected?.invitation_draft) return;
    await navigator.clipboard.writeText(selected.invitation_draft);
    setFeedback("Invitation draft copied to clipboard.");
  };

  const selectInterview = (item: InterviewItem) => {
    setSelected(item);
    setEditStart(item.scheduled_start ? item.scheduled_start.slice(0, 16) : "");
    setEditLocation(item.meeting_location ?? "");
    setEditStatus(item.status);
  };

  const handleUpdateInterview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected) return;
    setBusy(true);
    setError(null);
    setFeedback(null);
    try {
      const updated = await apiRequest<InterviewItem>(`/interviews/${selected.id}`, {
        method: "PATCH",
        body: {
          scheduled_start: editStart ? new Date(editStart).toISOString() : null,
          meeting_location: editLocation || null,
          status: editStatus,
        },
      });
      setInterviews((prev) => prev.map((i) => (i.id === updated.id ? updated : i)));
      selectInterview(updated);
      setFeedback("Interview updated and invite draft refreshed (audit logged).");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to update interview.");
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <PageLoader label="Loading interviews..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[#172923]">
            Interviews &amp; AI Prep
          </h1>
          <p className="mt-0.5 text-sm text-[#63716A]">
            Timezone-safe scheduling, editable AI question drafts, and
            independent human rubric feedback.
          </p>
        </div>
        <Button onClick={() => setShowCreate((v) => !v)}>
          {showCreate ? (
            <>
              <X className="h-4 w-4" /> Close
            </>
          ) : (
            <>
              <Plus className="h-4 w-4" /> Schedule Interview
            </>
          )}
        </Button>
      </div>

      {error && <Alert tone="error" message={error} />}
      {feedback && <Alert tone="success" message={feedback} />}

      {showCreate && (
        <Card className="p-6">
          <h2 className="mb-4 text-sm font-semibold text-[#172923]">
            Schedule Interview Round
          </h2>
          <form onSubmit={(e) => void handleSchedule(e)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              <Field label="Application" required>
                <Select required value={appId} onChange={(e) => setAppId(e.target.value)}>
                  <option value="">Select candidate &amp; role...</option>
                  {applications.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.candidate_name} — {a.job_title}
                    </option>
                  ))}
                </Select>
              </Field>
              <Field label="Round name" required>
                <Input required value={roundName} onChange={(e) => setRoundName(e.target.value)} />
              </Field>
              <Field label="Type">
                <Select value={intType} onChange={(e) => setIntType(e.target.value)}>
                  <option value="technical">Technical</option>
                  <option value="behavioral">Behavioral</option>
                  <option value="hr">HR</option>
                </Select>
              </Field>
              <Field label="Scheduled date & time">
                <Input
                  type="datetime-local"
                  value={scheduledStart}
                  onChange={(e) => setScheduledStart(e.target.value)}
                />
              </Field>
              <Field label="Timezone">
                <Input value={timezone} onChange={(e) => setTimezone(e.target.value)} />
              </Field>
              <Field label="Duration (minutes)">
                <Input
                  type="number"
                  min={15}
                  max={240}
                  value={duration}
                  onChange={(e) => setDuration(e.target.value)}
                />
              </Field>
              <Field label="Meeting link / location">
                <Input
                  placeholder="Google Meet or Office room"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </Field>
            </div>
            <div className="flex justify-end">
              <Button type="submit" loading={busy}>
                Save Interview
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-3 lg:col-span-4">
          {interviews.length === 0 ? (
            <EmptyState
              icon={<CalendarClock className="h-5 w-5" />}
              title="No interviews scheduled"
              description="Schedule a round to generate role-specific AI questions and collect interviewer feedback."
            />
          ) : (
            interviews.map((i) => (
              <Card
                key={i.id}
                onClick={() => selectInterview(i)}
                className={`cursor-pointer p-4 transition-colors hover:border-[#6D9C82] ${
                  selected?.id === i.id ? "border-[#173B32] ring-1 ring-[#173B32]/20" : ""
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-[#172923]">
                      {i.candidate_name}
                    </p>
                    <p className="truncate text-xs text-[#63716A]">{i.job_title}</p>
                    <p className="mt-1 text-[11px] text-[#63716A]">
                      {i.round_name} · {i.duration_minutes}m ({i.timezone})
                    </p>
                  </div>
                  <Badge tone={statusBadgeTone(i.status)}>{formatLabel(i.status)}</Badge>
                </div>
              </Card>
            ))
          )}
        </div>

        <div className="space-y-4 lg:col-span-8">
          {!selected ? (
            <EmptyState
              icon={<ClipboardList className="h-5 w-5" />}
              title="Select an interview"
              description="Open an interview round to draft AI questions, copy the invitation text, or submit human feedback."
            />
          ) : (
            <>
              <Card className="space-y-4 p-6">
                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[#E1E6DF] pb-4">
                  <div>
                    <h2 className="text-base font-semibold text-[#172923]">
                      {selected.candidate_name} — {selected.round_name}
                    </h2>
                    <p className="text-xs text-[#63716A]">
                      {selected.job_title} · {formatLabel(selected.interview_type)} ·{" "}
                      {selected.duration_minutes} min ({selected.timezone})
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Link
                      href={`/dashboard/communications?application_id=${selected.application_id}&interview_id=${selected.id}&comm_type=interview_invitation`}
                      className="inline-flex h-8 items-center gap-1.5 rounded-lg border border-[#E1E6DF] bg-white px-3 text-xs font-medium text-[#173B32] hover:bg-[#EDF2EC]"
                    >
                      <Mail className="h-3.5 w-3.5" /> Draft Invite / Reminder
                    </Link>
                    <Button variant="secondary" size="sm" onClick={() => void copyInvite()}>
                      <Copy className="h-3.5 w-3.5" /> Copy Invite
                    </Button>
                    <Button size="sm" loading={busy} onClick={() => void handleGenerateQuestions()}>
                      <Sparkles className="h-3.5 w-3.5" /> Draft AI Questions
                    </Button>
                  </div>
                </div>

                <form
                  onSubmit={(e) => void handleUpdateInterview(e)}
                  className="grid gap-3 rounded-xl border border-[#E1E6DF] bg-[#EAF0E9]/40 p-4 sm:grid-cols-4"
                >
                  <Field label="Reschedule date & time">
                    <Input
                      type="datetime-local"
                      value={editStart}
                      onChange={(e) => setEditStart(e.target.value)}
                    />
                  </Field>
                  <Field label="Link / location">
                    <Input
                      value={editLocation}
                      onChange={(e) => setEditLocation(e.target.value)}
                    />
                  </Field>
                  <Field label="Status">
                    <Select
                      value={editStatus}
                      onChange={(e) => setEditStatus(e.target.value)}
                    >
                      <option value="scheduled">Scheduled</option>
                      <option value="rescheduled">Rescheduled</option>
                      <option value="completed">Completed</option>
                      <option value="cancelled">Cancelled</option>
                    </Select>
                  </Field>
                  <div className="flex items-end">
                    <Button type="submit" size="sm" loading={busy} className="w-full">
                      Update Schedule
                    </Button>
                  </div>
                </form>

                <div className="space-y-2.5">
                  <h3 className="text-xs font-semibold uppercase tracking-wide text-[#63716A]">
                    Question Pack ({selected.questions.length}) — Human Approval Required
                  </h3>
                  {selected.questions.length === 0 ? (
                    <p className="text-xs text-[#63716A]">
                      No questions yet. Click &ldquo;Draft AI Questions&rdquo; to generate an editable rubric pack.
                    </p>
                  ) : (
                    selected.questions.map((q) => (
                      <div
                        key={q.id}
                        className="rounded-xl border border-[#E1E6DF] bg-[#F5F1E8]/55 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-1.5">
                            <Badge tone="neutral">{formatLabel(q.category)}</Badge>
                            <Badge tone="amber">{formatLabel(q.difficulty)}</Badge>
                            <Badge tone={q.is_approved ? "green" : "neutral"}>
                              {q.is_approved ? "Approved" : "Draft"}
                            </Badge>
                          </div>
                          <Button
                            variant="secondary"
                            size="sm"
                            onClick={() => void handleApprove(q)}
                          >
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            {q.is_approved ? "Unapprove" : "Approve"}
                          </Button>
                        </div>
                        <p className="mt-2 text-sm font-medium text-[#172923]">
                          {q.question_text}
                        </p>
                        {q.rubric_guidance && (
                          <p className="mt-1 text-xs text-[#63716A]">
                            Rubric: {q.rubric_guidance}
                          </p>
                        )}
                      </div>
                    ))
                  )}
                </div>
              </Card>

              <Card className="space-y-4 p-6">
                <h3 className="text-sm font-semibold text-[#172923]">
                  Human Interviewer Feedback (Separate from AI Drafts)
                </h3>
                {selected.feedback_entries.length > 0 && (
                  <div className="space-y-2">
                    {selected.feedback_entries.map((fb) => (
                      <div
                        key={fb.id}
                        className="rounded-lg border border-[#E1E6DF] bg-[#EAF0E9]/50 p-3 text-xs"
                      >
                        <Badge tone="blue">{formatLabel(fb.recommendation)}</Badge>
                        {fb.strengths && (
                          <p className="mt-1.5 text-[#172923]">
                            <strong>Strengths:</strong> {fb.strengths}
                          </p>
                        )}
                        {fb.concerns && (
                          <p className="mt-1 text-[#63716A]">
                            <strong>Concerns:</strong> {fb.concerns}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
                <form onSubmit={(e) => void handleFeedback(e)} className="space-y-3">
                  <div className="grid gap-3 sm:grid-cols-2">
                    <Field label="Strengths observed">
                      <Textarea
                        rows={2}
                        value={fbStrengths}
                        onChange={(e) => setFbStrengths(e.target.value)}
                      />
                    </Field>
                    <Field label="Concerns / open questions">
                      <Textarea
                        rows={2}
                        value={fbConcerns}
                        onChange={(e) => setFbConcerns(e.target.value)}
                      />
                    </Field>
                  </div>
                  <div className="grid gap-3 sm:grid-cols-3">
                    <Field label="Recommendation">
                      <Select value={fbRec} onChange={(e) => setFbRec(e.target.value)}>
                        <option value="advance">Advance</option>
                        <option value="discuss">Discuss</option>
                        <option value="hold">Hold</option>
                      </Select>
                    </Field>
                    <div className="sm:col-span-2">
                      <Field label="Additional notes">
                        <Input value={fbNotes} onChange={(e) => setFbNotes(e.target.value)} />
                      </Field>
                    </div>
                  </div>
                  <div className="flex justify-end">
                    <Button type="submit" loading={busy}>
                      Submit Human Feedback
                    </Button>
                  </div>
                </form>
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
