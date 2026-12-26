from __future__ import annotations

from pydantic import BaseModel, Field

from ai_engine.config import AITask
from ai_engine.router import LLMRouter

COMM_PROMPT_VERSION = "comm-draft-v1"

_SYSTEM_PROMPT = (
    "You are SmartHire's recruitment communication drafting assistant. Write clear, respectful, "
    "inclusive candidate emails that ALWAYS require human review and approval before sending. "
    "NEVER promise offers, final selections, or automated rejections. NEVER reference protected "
    "characteristics. Leave concrete placeholders in square brackets when exact dates, links, or "
    "contacts are missing, and list every placeholder in `placeholders_to_verify`."
)


class CommunicationDraftOutput(BaseModel):
    subject: str = Field(min_length=3, max_length=240)
    body_draft: str = Field(min_length=10, max_length=6000)
    placeholders_to_verify: list[str] = Field(default_factory=list)


def _mock_communication_draft(
    *,
    comm_type: str,
    candidate_name: str,
    job_title: str,
    organization_name: str,
    tone: str,
    stage: str,
    interview_context: str | None = None,
) -> CommunicationDraftOutput:
    greeting = f"Dear {candidate_name}," if tone == "formal" else f"Hi {candidate_name},"
    closing = (
        f"Warm regards,\nHiring Team\n{organization_name}"
        if tone == "warm"
        else f"Best regards,\nRecruitment Team\n{organization_name}"
    )

    if comm_type == "application_confirmation":
        return CommunicationDraftOutput(
            subject=f"Application Received — {job_title} at {organization_name}",
            body_draft=(
                f"{greeting}\n\n"
                f"Thank you for applying for the {job_title} role at {organization_name}. "
                "We have received your application and our hiring team will review your profile "
                "carefully.\n\n"
                "We aim to share an update within [Expected Response Window, e.g. 5 business days]."
                "\n\n"
                f"{closing}"
            ),
            placeholders_to_verify=["Expected Response Window"],
        )

    if comm_type == "interview_invitation":
        details = interview_context or (
            "Date & Time: [Confirm Date/Time and Timezone]\n"
            "Duration: [Duration in minutes]\n"
            "Meeting Link / Location: [Insert Video Link or Office Address]"
        )
        return CommunicationDraftOutput(
            subject=f"Interview Invitation — {job_title} at {organization_name}",
            body_draft=(
                f"{greeting}\n\n"
                f"Thank you for your interest in the {job_title} position at {organization_name}. "
                "We would love to invite you to the next stage of our interview process.\n\n"
                f"{details}\n\n"
                "Please reply to confirm whether this slot works for you or suggest an "
                "alternative time.\n\n"
                f"{closing}"
            ),
            placeholders_to_verify=(
                ["Confirm Interview Slot", "Meeting Link / Location"]
                if not interview_context
                else ["Verify interviewer panel availability"]
            ),
        )

    if comm_type == "interview_reminder":
        details = interview_context or (
            "Date & Time: [Confirm Date/Time and Timezone]\n"
            "Meeting Link / Location: [Insert Video Link or Office Address]"
        )
        return CommunicationDraftOutput(
            subject=f"Reminder: Upcoming Interview for {job_title} — {organization_name}",
            body_draft=(
                f"{greeting}\n\n"
                f"This is a friendly reminder about your upcoming interview for the {job_title} "
                f"role at {organization_name}.\n\n"
                f"{details}\n\n"
                "If you need to reschedule or require any interview accommodations, please let us "
                "know as soon as possible.\n\n"
                f"{closing}"
            ),
            placeholders_to_verify=["Confirm Date/Time and Timezone", "Meeting Link / Location"],
        )

    if comm_type == "status_update":
        readable_stage = stage.replace("_", " ").title()
        return CommunicationDraftOutput(
            subject=f"Update on Your Application — {job_title} at {organization_name}",
            body_draft=(
                f"{greeting}\n\n"
                f"Thank you for your patience while we review applications for the {job_title} "
                f"role at {organization_name}. Your application is currently in the "
                f"{readable_stage} stage.\n\n"
                "Next steps: [Add specific recruiter update or expected timeline].\n\n"
                "Please feel free to reply if you have any questions.\n\n"
                f"{closing}"
            ),
            placeholders_to_verify=["Next steps / expected timeline"],
        )

    # Default: follow_up
    return CommunicationDraftOutput(
        subject=f"Following Up — {job_title} at {organization_name}",
        body_draft=(
            f"{greeting}\n\n"
            f"We wanted to follow up regarding your application for the {job_title} role at "
            f"{organization_name}.\n\n"
            "[Insert specific follow-up note or question for the candidate].\n\n"
            "We appreciate your time and look forward to hearing from you.\n\n"
            f"{closing}"
        ),
        placeholders_to_verify=["Specific follow-up note"],
    )


def draft_communication_with_router(
    *,
    comm_type: str,
    candidate_name: str,
    job_title: str,
    organization_name: str,
    stage: str,
    tone: str = "professional",
    custom_notes: str = "",
    interview_context: str | None = None,
    router: LLMRouter,
) -> tuple[CommunicationDraftOutput, str, str]:
    chain = router.resolve_chain(AITask.COMMUNICATION_DRAFT)
    primary = chain[0][0]
    if primary == "mock":
        draft = _mock_communication_draft(
            comm_type=comm_type,
            candidate_name=candidate_name,
            job_title=job_title,
            organization_name=organization_name,
            tone=tone,
            stage=stage,
            interview_context=interview_context,
        )
        router.generate_text(
            f"mock_comm_draft type={comm_type} tone={tone}",
            task=AITask.COMMUNICATION_DRAFT,
            prompt_version=COMM_PROMPT_VERSION,
        )
        return (
            draft,
            "mock",
            router.config.get_provider_config("mock").default_model or "mock-deterministic-v1",
        )

    prompt = (
        f"Communication Type: {comm_type}\n"
        f"Tone: {tone}\n"
        f"Candidate Name: {candidate_name}\n"
        f"Job Title: {job_title}\n"
        f"Organization: {organization_name}\n"
        f"Current Stage: {stage}\n"
        f"Interview Details: {interview_context or 'Not provided'}\n"
        f"Additional Recruiter Context: {custom_notes or 'None'}\n\n"
        "Draft a concise, respectful email with placeholders for any missing details."
    )
    res = router.generate_structured(
        prompt,
        CommunicationDraftOutput,
        task=AITask.COMMUNICATION_DRAFT,
        system=_SYSTEM_PROMPT,
        temperature=0.3,
        prompt_version=COMM_PROMPT_VERSION,
    )
    return res.data, res.provider, res.model
