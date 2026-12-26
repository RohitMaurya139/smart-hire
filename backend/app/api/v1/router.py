from __future__ import annotations

from app.api.v1 import (
    ai,
    analytics,
    applications,
    assistant,
    audit,
    auth,
    candidates,
    communications,
    interviews,
    jobs,
    matching,
    members,
    onboarding_records,
    organizations,
    public_jobs,
    resumes,
)
from fastapi import APIRouter

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(organizations.router)
api_v1_router.include_router(members.router)
api_v1_router.include_router(jobs.router)
api_v1_router.include_router(public_jobs.router)
api_v1_router.include_router(candidates.router)
api_v1_router.include_router(resumes.router)
api_v1_router.include_router(matching.router)
api_v1_router.include_router(applications.router)
api_v1_router.include_router(interviews.router)
api_v1_router.include_router(communications.router)
api_v1_router.include_router(onboarding_records.router)
api_v1_router.include_router(assistant.router)
api_v1_router.include_router(ai.router)
api_v1_router.include_router(analytics.router)
api_v1_router.include_router(audit.router)
