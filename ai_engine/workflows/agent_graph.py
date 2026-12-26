from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

AGENT_PROMPT_VERSION = "langgraph-recruiter-v1"

_WRITE_KEYWORDS = (
    "reject",
    "hire",
    "select candidate",
    "delete",
    "remove candidate",
    "send email",
    "auto-send",
    "auto reject",
    "move candidate",
)

_PREP_KEYWORDS = ("prepare", "draft", "interview pack", "set up interview", "everything for")
_SEARCH_KEYWORDS = ("find", "search", "top", "best", "compare", "who knows", "matching")
_STOPWORDS = frozenset(
    {
        "find",
        "search",
        "prepare",
        "draft",
        "interview",
        "interviews",
        "questions",
        "invite",
        "invites",
        "drafts",
        "everything",
        "for",
        "our",
        "the",
        "top",
        "best",
        "candidates",
        "candidate",
        "applicants",
        "applicant",
        "with",
        "and",
        "from",
        "about",
        "show",
        "list",
        "all",
        "compare",
        "who",
        "knows",
        "matching",
        "skill",
        "skills",
        "email",
        "emails",
        "pack",
    }
)


@dataclass(frozen=True)
class AgentToolbox:
    """Allowlisted, tenant-scoped backend tools injected per request.

    The graph can NEVER run arbitrary SQL or pass a client-supplied organization_id.
    """

    get_pipeline_summary: Callable[[], dict[str, Any]]
    search_candidates: Callable[[str, int], list[dict[str, Any]]]
    get_matching_evidence: Callable[[str], dict[str, Any]]
    draft_interview_pack: Callable[[str], dict[str, Any]]
    draft_communication: Callable[[str, str], dict[str, Any]]


@dataclass(frozen=True)
class AgentRunResult:
    reply: str
    tools_used: list[str]
    agent_steps: list[dict[str, Any]]
    provider: str
    model: str
    requires_confirmation: bool = False
    pending_action: dict[str, Any] | None = None
    graph_engine: str = "langgraph"


class AgentState(TypedDict, total=False):
    message: str
    intent: Literal["write_blocked", "prepare_top", "search", "pipeline_summary"]
    query_terms: str
    target_limit: int
    pipeline_summary: dict[str, Any]
    matched_candidates: list[dict[str, Any]]
    evidence_reports: list[dict[str, Any]]
    drafted_actions: list[dict[str, Any]]
    tools_used: list[str]
    agent_steps: list[dict[str, Any]]
    requires_confirmation: bool
    pending_action: dict[str, Any] | None
    reply: str
    provider: str
    model: str


def _extract_query_and_limit(message: str) -> tuple[str, int]:
    lower = message.lower()
    m = re.search(r"\btop\s+(\d{1,2})\b", lower)
    limit = max(1, min(int(m.group(1)), 5)) if m else 3
    tokens = [
        tok
        for tok in re.findall(r"[a-zA-Z0-9+#.]{2,}", lower)
        if tok not in _STOPWORDS and not tok.isdigit()
    ]
    return " ".join(tokens[:4]), limit


def build_recruiter_agent_graph(
    *,
    toolbox: AgentToolbox,
    router: LLMRouter,
) -> Any:
    """Compile a stateful LangGraph StateGraph orchestrating allowlisted tools."""

    def guardrail_node(state: AgentState) -> AgentState:
        msg = state.get("message", "")
        lower = msg.strip().lower()
        steps = list(state.get("agent_steps") or [])

        if any(kw in lower for kw in _WRITE_KEYWORDS):
            steps.append(
                {
                    "node": "guardrail",
                    "tool": "policy_check",
                    "summary": "Blocked autonomous write/reject/send intent.",
                }
            )
            return {
                "intent": "write_blocked",
                "requires_confirmation": True,
                "pending_action": {
                    "type": "human_review_required",
                    "reason": "Write/decision actions require explicit recruiter confirmation.",
                },
                "tools_used": ["policy_check"],
                "agent_steps": steps,
            }

        query_terms, limit = _extract_query_and_limit(msg)
        if any(kw in lower for kw in _PREP_KEYWORDS) and any(
            w in lower for w in ("candidate", "applicant", "top", "interview", "invite", "email")
        ):
            intent: Literal["write_blocked", "prepare_top", "search", "pipeline_summary"] = (
                "prepare_top"
            )
        elif any(kw in lower for kw in _SEARCH_KEYWORDS) and query_terms:
            intent = "search"
        else:
            intent = "pipeline_summary"

        steps.append(
            {
                "node": "guardrail",
                "tool": "intent_router",
                "summary": f"Routed intent='{intent}'"
                + (f" query='{query_terms}' limit={limit}" if query_terms else ""),
            }
        )
        return {
            "intent": intent,
            "query_terms": query_terms,
            "target_limit": limit,
            "tools_used": [],
            "agent_steps": steps,
            "requires_confirmation": False,
            "pending_action": None,
        }

    def route_after_guardrail(state: AgentState) -> str:
        intent = state.get("intent", "pipeline_summary")
        if intent == "write_blocked":
            return "guardrail_reply"
        if intent in ("prepare_top", "search"):
            return "search_candidates"
        return "pipeline_overview"

    def guardrail_reply_node(state: AgentState) -> AgentState:
        return {
            "reply": (
                "SmartHire never autonomously rejects, hires, deletes, emails, or moves "
                "candidates. Please review the candidate's evidence directly in Applications "
                "or Candidates and perform the change with explicit human confirmation."
            ),
            "provider": "policy-guardrail",
            "model": "human-in-the-loop-v1",
        }

    def pipeline_overview_node(state: AgentState) -> AgentState:
        summary = toolbox.get_pipeline_summary()
        tools = list(state.get("tools_used") or [])
        tools.append("get_pipeline_summary")
        steps = list(state.get("agent_steps") or [])
        steps.append(
            {
                "node": "pipeline_overview",
                "tool": "get_pipeline_summary",
                "summary": (
                    f"Loaded {summary.get('active_jobs', 0)} active job(s), "
                    f"{summary.get('total_applications', 0)} application(s)."
                ),
            }
        )
        return {
            "pipeline_summary": summary,
            "tools_used": tools,
            "agent_steps": steps,
        }

    def search_candidates_node(state: AgentState) -> AgentState:
        query = state.get("query_terms", "")
        limit = state.get("target_limit", 3)
        found = toolbox.search_candidates(query, limit)
        tools = list(state.get("tools_used") or [])
        tools.append("search_candidates")
        steps = list(state.get("agent_steps") or [])
        steps.append(
            {
                "node": "search_candidates",
                "tool": "search_candidates",
                "summary": f"Found {len(found)} candidate(s) matching '{query or 'all'}'.",
            }
        )
        return {
            "matched_candidates": found,
            "tools_used": tools,
            "agent_steps": steps,
        }

    def get_evidence_node(state: AgentState) -> AgentState:
        matched = state.get("matched_candidates") or []
        reports: list[dict[str, Any]] = []
        for row in matched:
            app_id = row.get("application_id")
            if app_id:
                reports.append(toolbox.get_matching_evidence(str(app_id)))
        tools = list(state.get("tools_used") or [])
        if reports:
            tools.append("get_matching_evidence")
        steps = list(state.get("agent_steps") or [])
        steps.append(
            {
                "node": "get_evidence",
                "tool": "get_matching_evidence",
                "summary": f"Collected {len(reports)} matching evidence report(s).",
            }
        )
        return {
            "evidence_reports": reports,
            "tools_used": tools,
            "agent_steps": steps,
        }

    def route_after_evidence(state: AgentState) -> str:
        if state.get("intent") == "prepare_top" and (state.get("matched_candidates") or []):
            return "prepare_drafts"
        return "synthesize"

    def prepare_drafts_node(state: AgentState) -> AgentState:
        matched = state.get("matched_candidates") or []
        drafted: list[dict[str, Any]] = []
        tools = list(state.get("tools_used") or [])
        steps = list(state.get("agent_steps") or [])

        for row in matched:
            app_id = row.get("application_id")
            if not app_id:
                continue
            pack = toolbox.draft_interview_pack(str(app_id))
            comm = toolbox.draft_communication(str(app_id), "interview_invitation")
            drafted.append(
                {
                    "candidate_name": row.get("candidate_name", ""),
                    "application_id": app_id,
                    "interview_id": pack.get("interview_id"),
                    "questions_drafted": pack.get("questions_drafted", 0),
                    "comm_id": comm.get("comm_id"),
                    "comm_status": comm.get("status", "draft"),
                }
            )

        if drafted:
            tools.extend(["draft_interview_pack", "draft_communication"])
        steps.append(
            {
                "node": "prepare_drafts",
                "tool": "draft_interview_pack + draft_communication",
                "summary": f"Prepared editable draft packs for {len(drafted)} application(s).",
            }
        )
        return {
            "drafted_actions": drafted,
            "tools_used": tools,
            "agent_steps": steps,
        }

    def synthesize_node(state: AgentState) -> AgentState:
        intent = state.get("intent", "pipeline_summary")
        msg = state.get("message", "")
        summary = state.get("pipeline_summary") or {}
        matched = state.get("matched_candidates") or []
        drafted = state.get("drafted_actions") or []
        evidence = state.get("evidence_reports") or []

        facts_lines: list[str] = []
        if summary:
            stage_counts = summary.get("stage_counts", {})
            stage_str = (
                ", ".join(f"{k}: {v}" for k, v in stage_counts.items() if v > 0)
                or "no applications yet"
            )
            facts_lines.append(
                f"Workspace: {summary.get('organization_name', 'Workspace')}\n"
                f"Active jobs: {summary.get('active_jobs', 0)} / {summary.get('total_jobs', 0)} "
                f"({', '.join(summary.get('job_titles', [])[:5]) or 'none'})\n"
                f"Candidates: {summary.get('total_candidates', 0)}\n"
                f"Applications: {summary.get('total_applications', 0)} ({stage_str})\n"
                f"Scheduled interviews: {summary.get('upcoming_interviews', 0)}"
            )
        if matched:
            lines = []
            for row in matched:
                cov = (
                    f"{row['coverage_percent']:.0f}% coverage"
                    if row.get("coverage_percent") is not None
                    else "not yet matched"
                )
                lines.append(
                    f"- {row['candidate_name']} ({row.get('job_title', 'unassigned')}, "
                    f"stage: {row.get('stage', 'n/a')}, {cov})"
                )
            facts_lines.append("Matched candidates:\n" + "\n".join(lines))
        if evidence:
            ev_lines = []
            for rep in evidence:
                ev_lines.append(
                    f"- {rep.get('candidate_name', 'Candidate')}: "
                    f"{rep.get('evidence_found', 0)} found, "
                    f"{rep.get('needs_verification', 0)} verify, "
                    f"{rep.get('not_found', 0)} not found"
                )
            facts_lines.append("Evidence summary:\n" + "\n".join(ev_lines))
        if drafted:
            d_lines = [
                f"- {d['candidate_name']}: {d['questions_drafted']} unapproved question(s) + "
                f"invite draft (status: {d['comm_status']})"
                for d in drafted
            ]
            facts_lines.append(
                "Prepared drafts (human approval required before sending/use):\n"
                + "\n".join(d_lines)
            )

        facts_block = "\n\n".join(facts_lines) or "No matching records found."
        chain = router.resolve_chain(AITask.RECRUITER_ASSISTANT)
        steps = list(state.get("agent_steps") or [])

        if chain[0][0] == "mock":
            if intent == "prepare_top" and drafted:
                reply = (
                    f"Prepared editable interview & invite drafts for {len(drafted)} candidate(s) "
                    "in your workspace (all questions start unapproved; emails stay in draft):\n\n"
                    f"{facts_block}"
                )
            elif intent in ("search", "prepare_top") and not matched:
                reply = (
                    f"No candidates in your workspace matched '{state.get('query_terms', '')}'. "
                    "Try uploading resumes in Resume Intelligence or broadening your search term."
                )
            elif intent == "search":
                reply = f"Here are the matching candidates found:\n\n{facts_block}"
            else:
                stage_counts = summary.get("stage_counts", {})
                stage_str = (
                    ", ".join(f"{k}: {v}" for k, v in stage_counts.items() if v > 0)
                    or "no applications yet"
                )
                reply = (
                    f"Snapshot for {summary.get('organization_name', 'Workspace')}: "
                    f"{summary.get('active_jobs', 0)} active job(s), "
                    f"{summary.get('total_candidates', 0)} candidate(s), "
                    f"{summary.get('total_applications', 0)} application(s) ({stage_str}), and "
                    f"{summary.get('upcoming_interviews', 0)} scheduled interview(s)."
                )
            router.generate_text(
                f"mock_langgraph_agent intent={intent} len={len(msg)}",
                task=AITask.RECRUITER_ASSISTANT,
                prompt_version=AGENT_PROMPT_VERSION,
            )
            steps.append(
                {
                    "node": "synthesize",
                    "tool": "mock_synthesizer",
                    "summary": "Generated grounded response from tool outputs.",
                }
            )
            return {
                "reply": reply,
                "provider": "mock",
                "model": router.config.get_provider_config("mock").default_model
                or "mock-deterministic-v1",
                "agent_steps": steps,
            }

        res = router.generate_text(
            f"Verified tool outputs:\n{facts_block}\n\nRecruiter request: {msg}",
            task=AITask.RECRUITER_ASSISTANT,
            system=(
                "You are SmartHire's multi-step recruiter agent. Summarize ONLY the verified "
                "tool outputs above clearly and concisely. Remind the user that drafted questions "
                "and emails require human approval. Never invent numbers."
            ),
            temperature=0.2,
            prompt_version=AGENT_PROMPT_VERSION,
        )
        steps.append(
            {
                "node": "synthesize",
                "tool": res.provider,
                "summary": f"Synthesized answer via {res.provider}/{res.model}.",
            }
        )
        return {
            "reply": res.text,
            "provider": res.provider,
            "model": res.model,
            "agent_steps": steps,
        }

    graph = StateGraph(AgentState)
    graph.add_node("guardrail", guardrail_node)
    graph.add_node("guardrail_reply", guardrail_reply_node)
    graph.add_node("pipeline_overview", pipeline_overview_node)
    graph.add_node("search_candidates", search_candidates_node)
    graph.add_node("get_evidence", get_evidence_node)
    graph.add_node("prepare_drafts", prepare_drafts_node)
    graph.add_node("synthesize", synthesize_node)

    graph.add_edge(START, "guardrail")
    graph.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "guardrail_reply": "guardrail_reply",
            "search_candidates": "search_candidates",
            "pipeline_overview": "pipeline_overview",
        },
    )
    graph.add_edge("guardrail_reply", END)
    graph.add_edge("pipeline_overview", "synthesize")
    graph.add_edge("search_candidates", "get_evidence")
    graph.add_conditional_edges(
        "get_evidence",
        route_after_evidence,
        {
            "prepare_drafts": "prepare_drafts",
            "synthesize": "synthesize",
        },
    )
    graph.add_edge("prepare_drafts", "synthesize")
    graph.add_edge("synthesize", END)
    return graph.compile()


def run_langgraph_recruiter_agent(
    *,
    message: str,
    toolbox: AgentToolbox,
    router: LLMRouter,
) -> AgentRunResult:
    compiled = build_recruiter_agent_graph(toolbox=toolbox, router=router)
    final_state: AgentState = compiled.invoke({"message": message})
    return AgentRunResult(
        reply=final_state.get("reply", "Unable to produce a response."),
        tools_used=final_state.get("tools_used", []),
        agent_steps=final_state.get("agent_steps", []),
        provider=final_state.get("provider", "mock"),
        model=final_state.get("model", ""),
        requires_confirmation=bool(final_state.get("requires_confirmation", False)),
        pending_action=final_state.get("pending_action"),
    )
