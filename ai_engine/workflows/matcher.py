from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

MATCHER_PROMPT_VERSION = "evidence-match-v1"

_MATCHER_SYSTEM_PROMPT = (
    "You are SmartHire's explainable evidence matcher. Compare ONE job's structured requirements "
    "against documented candidate profile/resume text ONLY. For each requirement set "
    "evidence_status to one of: 'evidence_found', 'needs_verification', or 'not_found'. "
    "Missing info MUST be 'not_found' (never treat absence as proof the candidate lacks a skill). "
    "NEVER speculate on personality, culture fit, job performance, or protected characteristics. "
    "Cite short verbatim excerpts whenever evidence exists."
)


@dataclass(frozen=True)
class RequirementSpec:
    requirement_id: str | None
    label: str
    description: str | None
    importance: str  # required | preferred
    weight: int


class RequirementEvidenceOutput(BaseModel):
    requirement_label: str
    evidence_status: Literal["evidence_found", "not_found", "needs_verification"]
    evidence_excerpt: str | None = None
    source_reference: str | None = None
    confidence: float = Field(default=0.7, ge=0.0, le=1.0)
    explanation: str = ""


class MatchingEvaluationOutput(BaseModel):
    items: list[RequirementEvidenceOutput] = Field(default_factory=list)
    summary: str = ""
    uncertainty_notes: str = ""


def compute_deterministic_coverage(
    requirements: list[RequirementSpec],
    items: list[RequirementEvidenceOutput],
) -> float:
    """Compute transparent weighted requirement coverage deterministically in Python.

    - `evidence_found` = 1.0 credit
    - `needs_verification` = 0.5 credit (pending human confirmation)
    - `not_found` = 0.0 credit (unknown — NOT a negative capability claim)
    """
    if not requirements:
        return 0.0
    status_by_label = {
        item.requirement_label.strip().lower(): item.evidence_status for item in items
    }
    total_weight = sum(max(1, r.weight) for r in requirements)
    if total_weight <= 0:
        return 0.0

    earned = 0.0
    for req in requirements:
        status = status_by_label.get(req.label.strip().lower(), "not_found")
        if status == "evidence_found":
            earned += req.weight * 1.0
        elif status == "needs_verification":
            earned += req.weight * 0.5
    return round((earned / total_weight) * 100.0, 1)


def _mock_match_evidence(
    *,
    requirements: list[RequirementSpec],
    candidate_skills: list[str],
    resume_text: str,
) -> MatchingEvaluationOutput:
    lower_skills = {s.strip().lower() for s in candidate_skills}
    haystack = f"{resume_text}\n" + " ".join(candidate_skills)
    lines = [ln.strip() for ln in resume_text.splitlines() if ln.strip()]

    results: list[RequirementEvidenceOutput] = []
    found_count = 0
    verify_count = 0
    unknown_count = 0

    for req in requirements:
        tokens = [
            tok
            for tok in re.split(r"[^A-Za-z0-9+.]+", req.label)
            if len(tok) >= 2 and tok.lower() not in {"and", "or", "with", "for", "the", "of", "in"}
        ]
        if not tokens:
            tokens = [req.label.strip()]

        matched_tokens = [
            t
            for t in tokens
            if t.lower() in lower_skills
            or re.search(rf"(?<![A-Za-z0-9]){re.escape(t)}(?![A-Za-z0-9])", haystack, re.IGNORECASE)
        ]

        if len(matched_tokens) == len(tokens) and tokens:
            found_count += 1
            excerpt = next(
                (ln[:220] for ln in lines if matched_tokens[0].lower() in ln.lower()),
                f"Listed skill match: {', '.join(matched_tokens)}",
            )
            results.append(
                RequirementEvidenceOutput(
                    requirement_label=req.label,
                    evidence_status="evidence_found",
                    evidence_excerpt=excerpt,
                    source_reference="Resume text / candidate profile",
                    confidence=0.85,
                    explanation="Direct mention found in documented candidate information.",
                )
            )
        elif matched_tokens:
            verify_count += 1
            excerpt = next(
                (ln[:220] for ln in lines if matched_tokens[0].lower() in ln.lower()),
                f"Partial keyword match: {', '.join(matched_tokens)}",
            )
            results.append(
                RequirementEvidenceOutput(
                    requirement_label=req.label,
                    evidence_status="needs_verification",
                    evidence_excerpt=excerpt,
                    source_reference="Resume text / candidate profile",
                    confidence=0.55,
                    explanation=(
                        f"Partial match ({', '.join(matched_tokens)}); verify full depth "
                        "during human review or interview."
                    ),
                )
            )
        else:
            unknown_count += 1
            results.append(
                RequirementEvidenceOutput(
                    requirement_label=req.label,
                    evidence_status="not_found",
                    evidence_excerpt=None,
                    source_reference=None,
                    confidence=0.4,
                    explanation=(
                        "Not explicitly found in provided resume/profile. "
                        "Treated as unknown — not proof the candidate lacks this requirement."
                    ),
                )
            )

    summary = (
        "Requirement coverage summary (decision-support only): "
        f"{found_count} with direct evidence, "
        f"{verify_count} needing verification, {unknown_count} not found in resume."
    )
    uncertainty = (
        "Generated using deterministic mock matcher over uploaded text/skills. "
        "Human recruiter review is mandatory before any pipeline decision."
    )
    return MatchingEvaluationOutput(items=results, summary=summary, uncertainty_notes=uncertainty)


def evaluate_match_with_router(
    *,
    job_title: str,
    requirements: list[RequirementSpec],
    candidate_skills: list[str],
    resume_text: str,
    router: LLMRouter,
) -> tuple[MatchingEvaluationOutput, float, str, str, str]:
    """Run explainable requirement-by-requirement matching via centralized `LLMRouter`.

    Returns `(output, coverage_percent, provider, model, prompt_version)`.
    """
    chain = router.resolve_chain(AITask.MATCHING_EXPLANATION)
    primary_provider = chain[0][0]

    if primary_provider == "mock":
        eval_out = _mock_match_evidence(
            requirements=requirements,
            candidate_skills=candidate_skills,
            resume_text=resume_text,
        )
        router.generate_text(
            f"mock_matching job={job_title[:60]} req_count={len(requirements)}",
            task=AITask.MATCHING_EXPLANATION,
            prompt_version=MATCHER_PROMPT_VERSION,
        )
        coverage = compute_deterministic_coverage(requirements, eval_out.items)
        return (
            eval_out,
            coverage,
            "mock",
            router.config.get_provider_config("mock").default_model or "mock-deterministic-v1",
            MATCHER_PROMPT_VERSION,
        )

    req_lines = [
        f"- [{r.importance} | weight={r.weight}] {r.label}: {r.description or ''}"
        for r in requirements
    ]
    prompt = (
        f"Job Title: {job_title}\n\n"
        f"Structured Requirements:\n" + "\n".join(req_lines) + "\n\n"
        f"Candidate Listed Skills: {', '.join(candidate_skills) or 'None listed'}\n\n"
        f"Candidate Resume Text:\n{resume_text[:14000]}"
    )
    result = router.generate_structured(
        prompt,
        MatchingEvaluationOutput,
        task=AITask.MATCHING_EXPLANATION,
        system=_MATCHER_SYSTEM_PROMPT,
        temperature=0.0,
        prompt_version=MATCHER_PROMPT_VERSION,
    )
    coverage = compute_deterministic_coverage(requirements, result.data.items)
    return result.data, coverage, result.provider, result.model, MATCHER_PROMPT_VERSION
