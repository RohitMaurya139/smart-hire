from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

INTERVIEW_PROMPT_VERSION = "interview-prep-v1"

_SYSTEM_PROMPT = (
    "You are SmartHire's interview preparation assistant. Generate job-related, fair, "
    "legally compliant interview questions with concise evaluation rubrics. "
    "NEVER ask about age, gender, religion, caste, ethnicity, marital status, disability, "
    "family plans, or salary history. Focus strictly on observable job competencies."
)


class GeneratedQuestion(BaseModel):
    category: Literal["technical", "behavioral", "hr"] = "technical"
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    question_text: str
    expected_concepts: str = ""
    rubric_guidance: str = ""


class InterviewPrepPack(BaseModel):
    questions: list[GeneratedQuestion] = Field(default_factory=list)


def _mock_generate_questions(
    *,
    job_title: str,
    requirements: list[str],
    verification_gaps: list[str],
    difficulty: str,
    count: int,
) -> InterviewPrepPack:
    focus_skill = requirements[0] if requirements else "core role fundamentals"
    gap_skill = (
        verification_gaps[0]
        if verification_gaps
        else (requirements[1] if len(requirements) > 1 else "system reliability")
    )
    diff = difficulty if difficulty in ("easy", "medium", "hard") else "medium"
    pool = [
        GeneratedQuestion(
            category="technical",
            difficulty=diff,  # type: ignore[arg-type]
            question_text=(
                f"Walk us through a recent project where you applied {focus_skill} "
                f"relevant to the {job_title} role. What trade-offs did you make?"
            ),
            expected_concepts=(
                f"Concrete architecture decisions, testing, outcomes with {focus_skill}."
            ),
            rubric_guidance=(
                "1–2: vague overview; 3: solid execution; 4–5: clear trade-offs & ownership."
            ),
        ),
        GeneratedQuestion(
            category="technical",
            difficulty=diff,  # type: ignore[arg-type]
            question_text=(
                f"How would you approach ramping up on or validating depth in {gap_skill} "
                "during your first 60 days?"
            ),
            expected_concepts="Structured debugging, documentation, measurable milestones.",
            rubric_guidance="Evaluates learning structure around areas needing verification.",
        ),
        GeneratedQuestion(
            category="behavioral",
            difficulty="medium",
            question_text=(
                "Describe a time requirements changed unexpectedly mid-sprint. "
                "How did you align stakeholders and deliver reliably?"
            ),
            expected_concepts="Proactive communication, scope prioritization, calm execution.",
            rubric_guidance="Look for specific personal actions and honest reflection.",
        ),
        GeneratedQuestion(
            category="hr",
            difficulty="easy",
            question_text=(
                "What kind of team collaboration, feedback cadence, and growth opportunities "
                "help you do your best work?"
            ),
            expected_concepts="Work-style clarity, expectation alignment, role motivation.",
            rubric_guidance=(
                "Assess practical role alignment — avoid subjective 'culture fit' bias."
            ),
        ),
        GeneratedQuestion(
            category="technical",
            difficulty=diff,  # type: ignore[arg-type]
            question_text=(
                f"In a {job_title} setting, how do you verify quality, security, and "
                "maintainability before shipping a change?"
            ),
            expected_concepts=(
                "Automated tests, code review discipline, observability, rollback safety."
            ),
            rubric_guidance="Reward pragmatic, reproducible practices tied to team velocity.",
        ),
    ]
    return InterviewPrepPack(questions=pool[: max(1, min(count, len(pool)))])


def generate_interview_pack_with_router(
    *,
    job_title: str,
    requirements: list[str],
    verification_gaps: list[str],
    difficulty: str = "medium",
    count: int = 4,
    router: LLMRouter,
) -> tuple[InterviewPrepPack, str, str]:
    chain = router.resolve_chain(AITask.INTERVIEW_PREPARATION)
    primary = chain[0][0]
    if primary == "mock":
        pack = _mock_generate_questions(
            job_title=job_title,
            requirements=requirements,
            verification_gaps=verification_gaps,
            difficulty=difficulty,
            count=count,
        )
        router.generate_text(
            f"mock_interview_prep job={job_title[:60]} count={count}",
            task=AITask.INTERVIEW_PREPARATION,
            prompt_version=INTERVIEW_PROMPT_VERSION,
        )
        return (
            pack,
            "mock",
            router.config.get_provider_config("mock").default_model or "mock-deterministic-v1",
        )

    prompt = (
        f"Job Title: {job_title}\n"
        f"Key Requirements: {', '.join(requirements) or 'General role competencies'}\n"
        f"Areas Needing Verification: {', '.join(verification_gaps) or 'None flagged'}\n"
        f"Difficulty: {difficulty}\n"
        f"Generate {count} diverse questions across technical, behavioral, and hr categories."
    )
    res = router.generate_structured(
        prompt,
        InterviewPrepPack,
        task=AITask.INTERVIEW_PREPARATION,
        system=_SYSTEM_PROMPT,
        temperature=0.3,
        prompt_version=INTERVIEW_PROMPT_VERSION,
    )
    return res.data, res.provider, res.model
