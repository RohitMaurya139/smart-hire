from __future__ import annotations

from app.core.config import get_settings
from app.core.exceptions import NotFoundError
from app.models.entities import Application, Candidate, Job
from app.permissions.roles import RECRUITING_ROLES, require_role
from app.repositories.audit_repo import AuditRepository
from app.repositories.job_repo import JobRepository
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ai_engine.embeddings import cosine_similarity, get_embedding_provider


class RediscoveredCandidateItem(BaseModel):
    candidate_id: str
    full_name: str
    current_title: str | None = None
    location: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = Field(default_factory=list)
    similarity_score: float
    similarity_percent: int
    shared_skills: list[str] = Field(default_factory=list)


class TalentRediscoveryResponse(BaseModel):
    job_id: str
    job_title: str
    provider: str
    model: str
    candidates_evaluated: int
    results: list[RediscoveredCandidateItem] = Field(default_factory=list)


def _build_job_text(job: Job) -> str:
    req_labels = " ".join(r.label for r in job.requirements)
    return " ".join(
        filter(
            None,
            [job.title, job.department, req_labels, job.description],
        )
    ).strip()


def _build_candidate_text(cand: Candidate) -> str:
    """Strictly bias-free, PII-minimized text (no email, phone, or protected traits)."""
    skills_str = " ".join(cand.skills or [])
    return " ".join(
        filter(
            None,
            [cand.current_title, skills_str, cand.summary],
        )
    ).strip()


class TalentRediscoveryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.job_repo = JobRepository(db)
        self.audit_repo = AuditRepository(db)

    def rediscover_for_job(
        self,
        *,
        org_id: str,
        actor_user_id: str,
        actor_role: str,
        job_id: str,
        limit: int = 10,
    ) -> TalentRediscoveryResponse:
        require_role(actor_role, RECRUITING_ROLES)
        job = self.job_repo.get_by_id(org_id, job_id)
        if not job:
            raise NotFoundError("Job not found.")

        cfg = get_settings()
        provider_name = (cfg.ai_embedding_provider or "mock").strip().lower()
        api_key = ""
        model_override: str | None = None
        base_url: str | None = None
        if provider_name == "gemini":
            api_key = cfg.gemini_api_key
            model_override = cfg.gemini_embedding_model
            base_url = cfg.gemini_base_url
        elif provider_name == "nvidia":
            api_key = cfg.nvidia_api_key
            model_override = cfg.nvidia_embedding_model
            base_url = cfg.nvidia_base_url

        embedder = get_embedding_provider(
            provider_name,
            api_key=api_key,
            model=model_override,
            base_url=base_url,
            timeout_seconds=cfg.ai_request_timeout_seconds,
        )
        model_tag = f"{embedder.name}:{embedder.default_model}"

        # Embed & cache job profile lazily
        if not job.embedding_vector or job.embedding_model != model_tag:
            j_res = embedder.embed_text(_build_job_text(job) or job.title, input_type="query")
            job.embedding_vector = j_res.vector
            job.embedding_model = model_tag

        # Exclude candidates who already applied to this exact job
        already_applied_ids = set(
            self.db.scalars(
                select(Application.candidate_id).where(
                    Application.organization_id == org_id,
                    Application.job_id == job.id,
                )
            ).all()
        )
        pool = list(
            self.db.scalars(
                select(Candidate)
                .options(selectinload(Candidate.applications))
                .where(Candidate.organization_id == org_id)
                .order_by(Candidate.created_at.desc())
            ).all()
        )
        eligible = [c for c in pool if c.id not in already_applied_ids]

        req_lower = {r.label.strip().lower() for r in job.requirements}
        job_vec = list(job.embedding_vector or [])
        scored: list[RediscoveredCandidateItem] = []

        for cand in eligible:
            if not cand.embedding_vector or cand.embedding_model != model_tag:
                c_text = _build_candidate_text(cand) or cand.current_title or "candidate"
                c_res = embedder.embed_text(c_text, input_type="passage")
                cand.embedding_vector = c_res.vector
                cand.embedding_model = model_tag

            sim = max(0.0, cosine_similarity(job_vec, list(cand.embedding_vector or [])))
            shared = [sk for sk in (cand.skills or []) if sk.strip().lower() in req_lower]
            # Transparently display clamped 0..100% similarity score
            sim_pct = min(100, max(0, int(round(sim * 100))))
            scored.append(
                RediscoveredCandidateItem(
                    candidate_id=cand.id,
                    full_name=cand.full_name,
                    current_title=cand.current_title,
                    location=cand.location,
                    total_experience_years=cand.total_experience_years,
                    skills=list(cand.skills or []),
                    similarity_score=round(sim, 4),
                    similarity_percent=sim_pct,
                    shared_skills=shared,
                )
            )

        scored.sort(key=lambda item: (item.similarity_score, len(item.shared_skills)), reverse=True)
        top_results = scored[: max(1, min(limit, 50))]

        self.audit_repo.log(
            organization_id=org_id,
            actor_user_id=actor_user_id,
            entity_type="job",
            entity_id=job.id,
            action="talent_rediscovery_run",
            metadata={
                "provider": embedder.name,
                "model": embedder.default_model,
                "evaluated": len(eligible),
                "returned": len(top_results),
            },
        )
        self.db.commit()

        return TalentRediscoveryResponse(
            job_id=job.id,
            job_title=job.title,
            provider=embedder.name,
            model=embedder.default_model,
            candidates_evaluated=len(eligible),
            results=top_results,
        )
