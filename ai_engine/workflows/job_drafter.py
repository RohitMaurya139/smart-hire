from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

JD_PROMPT_VERSION = "jd-draft-v1"

_SYSTEM_PROMPT = (
    "You are SmartHire's inclusive job description drafting assistant. Produce clear, "
    "outcome-focused descriptions with structured required vs. preferred criteria. "
    "Avoid exclusionary or biased wording (age, gender, 'rockstar', 'ninja', 'young team'). "
    "Always flag inclusive-language cautions for human review."
)

_BIAS_PATTERNS: list[tuple[str, str]] = [
    (
        r"\brockstar\b|\bninja\b|\bguru\b",
        "Consider neutral, concrete skill phrasing instead of buzzwords.",
    ),
    (
        r"\byoung\b|\byouthful\b|\bdigital native\b",
        "Avoid age-related phrasing; focus on relevant experience.",
    ),
    (r"\bmale\b|\bfemale\b|\bguys\b", "Use gender-neutral terms such as 'team' or 'candidates'."),
]


class DraftedRequirement(BaseModel):
    category: Literal[
        "skill", "experience", "education", "responsibility", "certification", "other"
    ] = "skill"
    label: str
    importance: Literal["required", "preferred"] = "required"
    weight: int = Field(default=6, ge=1, le=10)


class DraftedJobDescription(BaseModel):
    title: str
    description: str
    responsibilities: str
    qualifications: str
    requirements: list[DraftedRequirement] = Field(default_factory=list)
    inclusive_language_notes: list[str] = Field(default_factory=list)


def _check_inclusive_language(text: str) -> list[str]:
    notes: list[str] = []
    for pattern, message in _BIAS_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            notes.append(message)
    return notes


def _mock_draft_jd(*, title: str, notes: str, skills_hint: list[str]) -> DraftedJobDescription:
    clean_title = title.strip() or "Software Engineer"
    skill_list = [s.strip() for s in skills_hint if s.strip()] or [
        "Role fundamentals",
        "Problem solving",
        "Cross-functional collaboration",
    ]
    reqs = [
        DraftedRequirement(
            category="skill",
            label=skill,
            importance="required" if idx < 3 else "preferred",
            weight=8 if idx < 3 else 4,
        )
        for idx, skill in enumerate(skill_list[:6])
    ]
    flags = _check_inclusive_language(f"{title} {notes}")
    if not flags:
        flags = ["No obvious exclusionary phrases detected. Please review before publishing."]
    return DraftedJobDescription(
        title=clean_title,
        description=(
            f"We are looking for a {clean_title} to collaborate with product and "
            "engineering teams on measurable outcomes. "
            f"{notes.strip()}"
        ).strip(),
        responsibilities=(
            "- Own core deliverables end-to-end with clear documentation.\n"
            "- Collaborate respectfully in reviews and planning.\n"
            "- Measure impact, reliability, and maintainability."
        ),
        qualifications=(
            f"- Demonstrated hands-on experience with {', '.join(skill_list[:3])}.\n"
            "- Clear written and verbal communication skills."
        ),
        requirements=reqs,
        inclusive_language_notes=flags,
    )


def draft_job_with_router(
    *,
    title: str,
    notes: str = "",
    skills_hint: list[str] | None = None,
    router: LLMRouter,
) -> tuple[DraftedJobDescription, str, str]:
    hints = skills_hint or []
    chain = router.resolve_chain(AITask.JOB_ANALYSIS)
    if chain[0][0] == "mock":
        draft = _mock_draft_jd(title=title, notes=notes, skills_hint=hints)
        router.generate_text(
            f"mock_jd_draft title={title[:60]}",
            task=AITask.JOB_ANALYSIS,
            prompt_version=JD_PROMPT_VERSION,
        )
        return (
            draft,
            "mock",
            router.config.get_provider_config("mock").default_model or "mock-deterministic-v1",
        )

    prompt = (
        f"Draft a structured, inclusive job description for: {title}\n"
        f"Recruiter notes: {notes or 'None'}\n"
        f"Skills hint: {', '.join(hints) or 'Suggest appropriate job-related criteria'}"
    )
    res = router.generate_structured(
        prompt,
        DraftedJobDescription,
        task=AITask.JOB_ANALYSIS,
        system=_SYSTEM_PROMPT,
        temperature=0.3,
        prompt_version=JD_PROMPT_VERSION,
    )
    return res.data, res.provider, res.model
