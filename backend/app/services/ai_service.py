from __future__ import annotations

from app.core.config import Settings, get_settings
from app.models.entities import AIRun
from app.models.enums import AIRunStatus
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ai_engine import (
    AIExecutionRecord,
    AIRouterConfig,
    LLMRouter,
    ProviderConfig,
    TaskRoute,
)


def build_router_config(settings: Settings | None = None) -> AIRouterConfig:
    cfg = settings or get_settings()
    task_routes: dict[str, TaskRoute] = {}
    for task_name, spec in cfg.parsed_ai_task_routes.items():
        if not isinstance(spec, dict) or "provider" not in spec:
            continue
        provider_val = str(spec["provider"]).strip().lower()
        model_val = str(spec["model"]).strip() if spec.get("model") else None
        temp_raw = spec.get("temperature")
        temp_val = float(temp_raw) if isinstance(temp_raw, (int, float)) else None
        task_routes[task_name.strip().lower()] = TaskRoute(
            provider=provider_val,
            model=model_val,
            temperature=temp_val,
        )

    providers = {
        "mock": ProviderConfig(
            name="mock",
            default_model=(
                cfg.ai_default_model
                if cfg.ai_provider.strip().lower() == "mock" and cfg.ai_default_model
                else "mock-deterministic-v1"
            ),
            commercial_use_allowed_free=True,
        ),
        "gemini": ProviderConfig(
            name="gemini",
            api_key=cfg.gemini_api_key,
            base_url=cfg.gemini_base_url,
            default_model=cfg.gemini_model,
        ),
        "groq": ProviderConfig(
            name="groq",
            api_key=cfg.groq_api_key,
            base_url=cfg.groq_base_url,
            default_model=cfg.groq_model,
        ),
        "nvidia": ProviderConfig(
            name="nvidia",
            api_key=cfg.nvidia_api_key,
            base_url=cfg.nvidia_base_url,
            default_model=cfg.nvidia_model,
        ),
    }

    return AIRouterConfig(
        default_provider=cfg.ai_provider.strip().lower() or "mock",
        default_model=cfg.ai_default_model.strip(),
        fallback_providers=cfg.ai_fallback_provider_list,
        request_timeout_seconds=cfg.ai_request_timeout_seconds,
        max_retries_per_provider=cfg.ai_max_retries_per_provider,
        retry_backoff_seconds=cfg.ai_retry_backoff_seconds,
        max_retry_wait_seconds=cfg.ai_max_retry_wait_seconds,
        task_routes=task_routes,
        providers=providers,
    )


def create_ai_router(
    *,
    db: Session | None = None,
    organization_id: str | None = None,
    triggered_by_id: str | None = None,
    settings: Settings | None = None,
) -> LLMRouter:
    """Create a centralized `LLMRouter` wired to persist sanitized `ai_runs` records.

    All LangChain/LangGraph workflows and backend services MUST obtain their LLM client
    through this helper (never instantiate vendor SDKs directly).
    """
    router_config = build_router_config(settings)

    def _persist_run(record: AIExecutionRecord) -> None:
        if db is None or not organization_id:
            return
        note_parts: list[str] = []
        if record.fallback_used and record.fallback_from:
            note_parts.append(f"fallback_from={record.fallback_from}")
        if record.attempts > 1:
            note_parts.append(f"attempts={record.attempts}")
        if record.error_summary:
            note_parts.append(record.error_summary)
        summary = " | ".join(note_parts)[:500] if note_parts else None

        run = AIRun(
            organization_id=organization_id,
            triggered_by_id=triggered_by_id,
            task_type=record.task_type,
            provider=record.provider,
            model=record.model,
            prompt_version=record.prompt_version,
            status=(
                AIRunStatus.COMPLETED.value
                if record.status == "completed"
                else AIRunStatus.FAILED.value
            ),
            latency_ms=record.latency_ms,
            input_tokens=record.input_tokens,
            output_tokens=record.output_tokens,
            error_summary=summary,
        )
        db.add(run)
        db.commit()

    return LLMRouter(
        router_config,
        execution_logger=_persist_run if (db is not None and organization_id) else None,
    )


def list_ai_runs_for_org(
    db: Session,
    organization_id: str,
    *,
    task_type: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AIRun], int]:
    filters = [AIRun.organization_id == organization_id]
    if task_type:
        filters.append(AIRun.task_type == task_type.strip().lower())
    total = db.scalar(select(func.count()).select_from(AIRun).where(*filters)) or 0
    items = list(
        db.scalars(
            select(AIRun)
            .where(*filters)
            .order_by(AIRun.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )
    return items, total
