from __future__ import annotations

from app.api.deps import CurrentContext, get_current_context
from app.db.session import get_db
from app.schemas.candidate import (
    CandidateCreateRequest,
    CandidateResponse,
    CandidateUpdateRequest,
)
from app.schemas.common import PaginatedResponse
from app.services.candidate_service import CandidateService
from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.get("", response_model=PaginatedResponse[CandidateResponse])
def list_candidates(
    search: str | None = None,
    location: str | None = None,
    min_experience: float | None = Query(default=None, ge=0),
    max_experience: float | None = Query(default=None, ge=0),
    skill: str | None = None,
    consent_only: bool = False,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> PaginatedResponse[CandidateResponse]:
    return CandidateService(db).list_candidates(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        search=search,
        location=location,
        min_experience=min_experience,
        max_experience=max_experience,
        skill=skill,
        consent_only=consent_only,
        page=page,
        page_size=page_size,
    )


@router.get("/export")
def export_candidates_csv(
    search: str | None = None,
    location: str | None = None,
    skill: str | None = None,
    consent_only: bool = False,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> Response:
    csv_body = CandidateService(db).export_candidates_csv(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        search=search,
        location=location,
        skill=skill,
        consent_only=consent_only,
    )
    return Response(
        content=csv_body,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="smarthire-candidates-export.csv"'
        },
    )


@router.post("", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
def create_candidate(
    payload: CandidateCreateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CandidateResponse:
    return CandidateService(db).create_candidate(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        payload=payload,
    )


@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate(
    candidate_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CandidateResponse:
    return CandidateService(db).get_candidate(
        org_id=ctx.organization.id,
        actor_role=ctx.role,
        candidate_id=candidate_id,
    )


@router.patch("/{candidate_id}", response_model=CandidateResponse)
def update_candidate(
    candidate_id: str,
    payload: CandidateUpdateRequest,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> CandidateResponse:
    return CandidateService(db).update_candidate(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        candidate_id=candidate_id,
        payload=payload,
    )


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_candidate(
    candidate_id: str,
    ctx: CurrentContext = Depends(get_current_context),
    db: Session = Depends(get_db),
) -> Response:
    CandidateService(db).delete_candidate(
        org_id=ctx.organization.id,
        actor_user_id=ctx.user.id,
        actor_role=ctx.role,
        candidate_id=candidate_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
