"""Seed local development database with STRICTLY SYNTHETIC Indian SMB sample data.

Usage (from repo root):
    backend/.venv/Scripts/python.exe scripts/seed_dev.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "backend"
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(BACKEND_DIR))

from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.models.entities import Candidate, Job, Organization, User  # noqa: E402
from app.models.enums import (  # noqa: E402
    ApplicationStage,
    EmploymentType,
    JobStatus,
    OrgRole,
    RequirementCategory,
    RequirementImportance,
    WorkMode,
)
from app.schemas.application import ApplicationCreateRequest, ApplicationStageUpdateRequest  # noqa: E402
from app.schemas.auth import RegisterRequest  # noqa: E402
from app.schemas.candidate import CandidateCreateRequest  # noqa: E402
from app.schemas.job import JobCreateRequest, JobRequirementInput  # noqa: E402
from app.services.application_service import ApplicationService  # noqa: E402
from app.services.auth_service import AuthService  # noqa: E402
from app.services.candidate_service import CandidateService  # noqa: E402
from app.services.job_service import JobService  # noqa: E402

DEMO_EMAIL = "ananya.demo@hireflow.example.com"
DEMO_PASSWORD = "DemoPassword123"


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if existing_user:
            print(f"Seed already present for {DEMO_EMAIL}. Skipping.")
            return

        auth = AuthService(db)
        reg = auth.register(
            RegisterRequest(
                full_name="Ananya Sharma",
                email=DEMO_EMAIL,
                password=DEMO_PASSWORD,
                organization_name="Kaveri Tech Solutions",
                industry="Software Services",
            )
        )
        org_id = reg.organization.id
        user_id = reg.user.id
        role = OrgRole.OWNER.value

        jobs_svc = JobService(db)
        job_backend = jobs_svc.create_job(
            org_id=org_id,
            actor_user_id=user_id,
            actor_role=role,
            payload=JobCreateRequest(
                title="Senior Backend Engineer (Python / FastAPI)",
                department="Engineering",
                location="Bengaluru",
                work_mode=WorkMode.HYBRID,
                employment_type=EmploymentType.FULL_TIME,
                experience_min_years=3,
                experience_max_years=6,
                salary_min=1600000,
                salary_max=2600000,
                currency="INR",
                description=(
                    "Design and maintain multi-tenant SaaS APIs powering SMB recruitment workflows."
                ),
                responsibilities=(
                    "Build FastAPI services, optimize PostgreSQL queries, review PRs, "
                    "and mentor junior devs."
                ),
                qualifications=(
                    "3+ years Python backend experience with SQLAlchemy and relational DB design."
                ),
                status=JobStatus.PUBLISHED,
                requirements=[
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="Python 3.11+",
                        importance=RequirementImportance.REQUIRED,
                        weight=9,
                    ),
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="FastAPI & REST APIs",
                        importance=RequirementImportance.REQUIRED,
                        weight=9,
                    ),
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="PostgreSQL & SQLAlchemy",
                        importance=RequirementImportance.REQUIRED,
                        weight=8,
                    ),
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="Docker",
                        importance=RequirementImportance.PREFERRED,
                        weight=4,
                    ),
                ],
            ),
        )
        job_frontend = jobs_svc.create_job(
            org_id=org_id,
            actor_user_id=user_id,
            actor_role=role,
            payload=JobCreateRequest(
                title="Frontend Engineer (Next.js / TypeScript)",
                department="Engineering",
                location="Pune",
                work_mode=WorkMode.REMOTE,
                employment_type=EmploymentType.FULL_TIME,
                experience_min_years=2,
                experience_max_years=5,
                salary_min=1200000,
                salary_max=2000000,
                currency="INR",
                description=(
                    "Craft accessible, fast B2B recruiter dashboards with Next.js App Router "
                    "and Tailwind CSS."
                ),
                status=JobStatus.PUBLISHED,
                requirements=[
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="TypeScript (strict)",
                        importance=RequirementImportance.REQUIRED,
                        weight=9,
                    ),
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="Next.js & React",
                        importance=RequirementImportance.REQUIRED,
                        weight=9,
                    ),
                    JobRequirementInput(
                        category=RequirementCategory.SKILL,
                        label="Tailwind CSS",
                        importance=RequirementImportance.PREFERRED,
                        weight=5,
                    ),
                ],
            ),
        )
        jobs_svc.create_job(
            org_id=org_id,
            actor_user_id=user_id,
            actor_role=role,
            payload=JobCreateRequest(
                title="Technical Recruiter",
                department="People & Talent",
                location="Hyderabad",
                work_mode=WorkMode.ONSITE,
                employment_type=EmploymentType.FULL_TIME,
                experience_min_years=2,
                experience_max_years=4,
                salary_min=700000,
                salary_max=1100000,
                currency="INR",
                description=(
                    "Partner with hiring managers across engineering and product roles "
                    "(draft awaiting review)."
                ),
                status=JobStatus.DRAFT,
                requirements=[
                    JobRequirementInput(
                        category=RequirementCategory.EXPERIENCE,
                        label="Full-cycle IT hiring",
                        importance=RequirementImportance.REQUIRED,
                        weight=8,
                    ),
                ],
            ),
        )

        cand_svc = CandidateService(db)
        synthetic_candidates = [
            (
                "Rohan Kulkarni",
                "rohan.k@example.com",
                "Bengaluru",
                "Backend Developer",
                4.5,
                ["Python", "FastAPI", "PostgreSQL", "Docker"],
                job_backend.id,
                ApplicationStage.INTERVIEW,
            ),
            (
                "Meera Nair",
                "meera.n@example.com",
                "Kochi",
                "Software Engineer",
                3.0,
                ["Python", "Django", "PostgreSQL", "Redis"],
                job_backend.id,
                ApplicationStage.SHORTLISTED,
            ),
            (
                "Vikram Deshmukh",
                "vikram.d@example.com",
                "Pune",
                "Frontend Developer",
                3.5,
                ["TypeScript", "React", "Next.js", "Tailwind CSS"],
                job_frontend.id,
                ApplicationStage.SCREENING,
            ),
            (
                "Priya Iyer",
                "priya.i@example.com",
                "Chennai",
                "UI Engineer",
                2.5,
                ["React", "TypeScript", "CSS", "Jest"],
                job_frontend.id,
                ApplicationStage.APPLIED,
            ),
            (
                "Siddharth Verma",
                "siddharth.v@example.com",
                "Noida",
                "API Engineer",
                5.0,
                ["Python", "FastAPI", "SQLAlchemy", "AWS"],
                job_backend.id,
                ApplicationStage.SELECTED,
            ),
        ]

        app_svc = ApplicationService(db)
        for name, email, loc, title, exp, skills, job_id, target_stage in synthetic_candidates:
            cand = cand_svc.create_candidate(
                org_id=org_id,
                actor_user_id=user_id,
                actor_role=role,
                payload=CandidateCreateRequest(
                    full_name=name,
                    email=email,
                    location=loc,
                    current_title=title,
                    total_experience_years=exp,
                    skills=skills,
                    source="synthetic_seed",
                    consent_given=True,
                ),
            )
            created_app = app_svc.create_application(
                org_id=org_id,
                actor_user_id=user_id,
                actor_role=role,
                payload=ApplicationCreateRequest(
                    job_id=job_id,
                    candidate_id=cand.id,
                    source="synthetic_seed",
                    cover_note="Synthetic candidate profile created strictly for local testing.",
                ),
            )
            if target_stage != ApplicationStage.APPLIED:
                app_svc.update_stage(
                    org_id=org_id,
                    actor_user_id=user_id,
                    actor_role=role,
                    app_id=created_app.id,
                    payload=ApplicationStageUpdateRequest(
                        stage=target_stage,
                        decision_reason="Sample human workflow stage (synthetic seed).",
                    ),
                )

        print("Seeded synthetic workspace successfully!")
        print("  Workspace: Kaveri Tech Solutions")
        print(f"  Demo Login: {DEMO_EMAIL}")
        print(f"  Demo Password: {DEMO_PASSWORD}")
        job_count = db.query(Job).count()
        cand_count = db.query(Candidate).count()
        org_count = db.query(Organization).count()
        print(f"  Jobs: {job_count}, Candidates: {cand_count}, Orgs: {org_count}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
