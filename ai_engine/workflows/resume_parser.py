from __future__ import annotations

import re

from pydantic import BaseModel, Field

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

RESUME_PARSER_PROMPT_VERSION = "resume-parse-v1"

_RESUME_SYSTEM_PROMPT = (
    "You are SmartHire's structured resume extractor. Extract ONLY facts explicitly stated "
    "in the resume text. Return null for missing fields — NEVER invent or guess details. "
    "Do NOT extract age, gender, religion, caste, ethnicity, marital status, disability, "
    "or photograph details. Include short verbatim evidence excerpts for skills and roles."
)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}")
_YEARS_RE = re.compile(r"(\d+(?:\.\d+)?)\+?\s*years?", re.IGNORECASE)

_KNOWN_SKILLS_VOCAB = (
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "SQLAlchemy",
    "PostgreSQL",
    "MySQL",
    "SQLite",
    "MongoDB",
    "Redis",
    "TypeScript",
    "JavaScript",
    "React",
    "Next.js",
    "Node.js",
    "Tailwind CSS",
    "HTML",
    "CSS",
    "Docker",
    "Kubernetes",
    "AWS",
    "GCP",
    "Azure",
    "Git",
    "Linux",
    "Pytest",
    "Jest",
    "GraphQL",
    "REST API",
    "LangChain",
    "LangGraph",
    "Pandas",
    "NumPy",
    "Excel",
    "Recruitment",
    "Sourcing",
    "ATS",
    "Java",
    "Go",
    "C++",
)


class ParsedSkill(BaseModel):
    skill_name: str
    evidence_excerpt: str | None = None
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class ParsedExperience(BaseModel):
    company: str
    title: str
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False
    description: str | None = None
    evidence_excerpt: str | None = None


class ParsedEducation(BaseModel):
    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    graduation_year: str | None = None
    evidence_excerpt: str | None = None


class ParsedResumeOutput(BaseModel):
    """Strict schema — excludes all protected characteristics by design."""

    full_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    current_title: str | None = None
    total_experience_years: float | None = Field(default=None, ge=0, le=60)
    summary: str | None = None
    skills: list[ParsedSkill] = Field(default_factory=list)
    experiences: list[ParsedExperience] = Field(default_factory=list)
    education: list[ParsedEducation] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    uncertain_fields: list[str] = Field(default_factory=list)


def _find_excerpt(text: str, term: str) -> str | None:
    for line in text.splitlines():
        if term.lower() in line.lower():
            return line.strip()[:220]
    return None


def _mock_parse_resume(resume_text: str) -> ParsedResumeOutput:
    """Deterministic local heuristic parser for zero-key dev/tests (never fabricates facts)."""
    lines = [
        ln.strip() for ln in resume_text.splitlines() if ln.strip() and not ln.startswith("[Page ")
    ]
    full_name = (
        lines[0][:120] if lines and len(lines[0].split()) <= 5 and "@" not in lines[0] else None
    )

    email_match = _EMAIL_RE.search(resume_text)
    phone_match = _PHONE_RE.search(resume_text)
    years_match = _YEARS_RE.search(resume_text)

    skills: list[ParsedSkill] = []
    for skill in _KNOWN_SKILLS_VOCAB:
        pattern = re.compile(rf"(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])", re.IGNORECASE)
        if pattern.search(resume_text):
            skills.append(
                ParsedSkill(
                    skill_name=skill,
                    evidence_excerpt=_find_excerpt(resume_text, skill),
                    confidence=0.85,
                )
            )

    uncertain: list[str] = []
    if not full_name:
        uncertain.append("full_name")
    if not email_match:
        uncertain.append("email")
    if not years_match:
        uncertain.append("total_experience_years")

    education: list[ParsedEducation] = []
    edu_keywords = (
        "b.tech",
        "b.e.",
        "m.tech",
        "b.sc",
        "m.sc",
        "bachelor",
        "master",
        "university",
        "institute",
    )
    for line in lines:
        if any(k in line.lower() for k in edu_keywords):
            year_m = re.search(r"\b(19|20)\d{2}\b", line)
            education.append(
                ParsedEducation(
                    institution=line[:180],
                    graduation_year=year_m.group(0) if year_m else None,
                    evidence_excerpt=line[:220],
                )
            )
            if len(education) >= 2:
                break

    summary_lines = [ln for ln in lines[:4] if "@" not in ln and not _PHONE_RE.search(ln)]
    return ParsedResumeOutput(
        full_name=full_name,
        email=email_match.group(0).lower() if email_match else None,
        phone=phone_match.group(0) if phone_match else None,
        total_experience_years=float(years_match.group(1)) if years_match else None,
        summary=" · ".join(summary_lines[:2])[:400] if summary_lines else None,
        skills=skills,
        education=education,
        uncertain_fields=uncertain,
    )


def parse_resume_with_router(
    *,
    resume_text: str,
    router: LLMRouter,
) -> tuple[ParsedResumeOutput, str, str, str]:
    """Parse resume text through the centralized `LLMRouter`.

    Returns `(parsed_output, provider_used, model_used, prompt_version)`.
    """
    chain = router.resolve_chain(AITask.RESUME_EXTRACTION)
    primary_provider = chain[0][0]

    if primary_provider == "mock":
        # Still route execution metadata through router so `ai_runs` logs cleanly
        mock_data = _mock_parse_resume(resume_text)
        router.generate_text(
            f"mock_resume_extraction chars={len(resume_text)}",
            task=AITask.RESUME_EXTRACTION,
            prompt_version=RESUME_PARSER_PROMPT_VERSION,
        )
        return (
            mock_data,
            "mock",
            router.config.get_provider_config("mock").default_model or "mock-deterministic-v1",
            RESUME_PARSER_PROMPT_VERSION,
        )

    truncated = resume_text[:18000]
    prompt = (
        f"Extract structured, job-relevant fields from the following resume text:\n\n{truncated}"
    )
    result = router.generate_structured(
        prompt,
        ParsedResumeOutput,
        task=AITask.RESUME_EXTRACTION,
        system=_RESUME_SYSTEM_PROMPT,
        temperature=0.0,
        prompt_version=RESUME_PARSER_PROMPT_VERSION,
    )
    return result.data, result.provider, result.model, RESUME_PARSER_PROMPT_VERSION
