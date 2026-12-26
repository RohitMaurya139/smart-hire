from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

ASSISTANT_PROMPT_VERSION = "recruiter-assistant-v1"

_WRITE_KEYWORDS = (
    "reject",
    "hire",
    "select",
    "shortlist",
    "delete",
    "remove",
    "send email",
    "move candidate",
)


@dataclass(frozen=True)
class AssistantContextSnapshot:
    """Strictly pre-aggregated, tenant-scoped read-only facts from backend services."""

    organization_name: str
    active_jobs: int
    total_jobs: int
    total_candidates: int
    total_applications: int
    stage_counts: dict[str, int]
    upcoming_interviews: int
    job_titles: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AssistantResponsePayload:
    reply: str
    tools_used: list[str]
    provider: str
    model: str
    requires_confirmation: bool = False
    pending_action: dict[str, Any] | None = None


def run_recruiter_assistant(
    *,
    message: str,
    snapshot: AssistantContextSnapshot,
    router: LLMRouter,
) -> AssistantResponsePayload:
    """Execute read-only workspace assistant via centralized `LLMRouter`.

    Guarantees:
    - Never runs arbitrary model-generated SQL.
    - Enforces human confirmation for any requested write/stage/delete action.
    - Operates exclusively on pre-scoped `AssistantContextSnapshot`.
    """
    lower = message.strip().lower()
    is_write_intent = any(kw in lower for kw in _WRITE_KEYWORDS)
    tools_used = ["get_analytics_overview", "list_active_jobs", "list_interviews"]

    if is_write_intent:
        return AssistantResponsePayload(
            reply=(
                "SmartHire never autonomously rejects, hires, deletes, emails, or moves "
                "candidates. Please review the candidate's evidence directly in Applications "
                "or Candidates and perform the change with human confirmation."
            ),
            tools_used=tools_used,
            provider="policy-guardrail",
            model="human-in-the-loop-v1",
            requires_confirmation=True,
            pending_action={
                "type": "human_review_required",
                "reason": "Write/decision actions require explicit recruiter confirmation.",
            },
        )

    stage_summary = (
        ", ".join(f"{k}: {v}" for k, v in snapshot.stage_counts.items() if v > 0)
        or "no applications yet"
    )
    facts_block = (
        f"Workspace: {snapshot.organization_name}\n"
        f"Active jobs: {snapshot.active_jobs} / {snapshot.total_jobs} total "
        f"({', '.join(snapshot.job_titles[:5]) or 'none'})\n"
        f"Candidates: {snapshot.total_candidates}\n"
        f"Applications: {snapshot.total_applications} ({stage_summary})\n"
        f"Scheduled interviews: {snapshot.upcoming_interviews}"
    )

    chain = router.resolve_chain(AITask.RECRUITER_ASSISTANT)
    if chain[0][0] == "mock":
        if "interview" in lower:
            reply = (
                f"In {snapshot.organization_name}, you have {snapshot.upcoming_interviews} "
                f"scheduled interview(s) and {snapshot.stage_counts.get('interview', 0)} "
                "application(s) in the Interview stage. Open Interviews to prepare draft rubrics."
            )
        elif "job" in lower or "role" in lower:
            jobs_str = ", ".join(snapshot.job_titles[:5]) or "none published yet"
            reply = (
                f"You currently have {snapshot.active_jobs} active opening(s) out of "
                f"{snapshot.total_jobs} total: {jobs_str}."
            )
        else:
            reply = (
                f"Snapshot for {snapshot.organization_name}: "
                f"{snapshot.active_jobs} active job(s), {snapshot.total_candidates} candidate(s), "
                f"{snapshot.total_applications} application(s) ({stage_summary}), and "
                f"{snapshot.upcoming_interviews} scheduled interview(s)."
            )
        router.generate_text(
            f"mock_assistant query_len={len(message)}",
            task=AITask.RECRUITER_ASSISTANT,
            prompt_version=ASSISTANT_PROMPT_VERSION,
        )
        return AssistantResponsePayload(
            reply=reply,
            tools_used=tools_used,
            provider="mock",
            model=router.config.get_provider_config("mock").default_model
            or "mock-deterministic-v1",
        )

    res = router.generate_text(
        f"Verified workspace metrics (read-only):\n{facts_block}\n\nRecruiter question: {message}",
        task=AITask.RECRUITER_ASSISTANT,
        system=(
            "You are SmartHire's recruiter assistant. Answer concisely using ONLY the "
            "verified workspace metrics provided. Never invent numbers or suggest autonomous "
            "hiring/rejection decisions."
        ),
        temperature=0.2,
        prompt_version=ASSISTANT_PROMPT_VERSION,
    )
    return AssistantResponsePayload(
        reply=res.text,
        tools_used=tools_used,
        provider=res.provider,
        model=res.model,
    )
