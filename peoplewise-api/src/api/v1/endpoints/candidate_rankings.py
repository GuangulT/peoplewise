from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.recruiting_service import RecruitingService, get_recruiting_service
from src.schemas.base import SuccessResponse
from src.schemas.recruiting import CandidateRankingCreate, CandidateRankingUpdate, CandidateRankingRead

router = APIRouter(prefix="/candidates/rankings", tags=["Candidate Rankings"])

@router.get("/", response_model=SuccessResponse)
async def list_rankings(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    job_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    result = await svc.list_rankings(db, job_id=job_id, page=page, limit=limit)
    data = {
        "items": [CandidateRankingRead.model_validate(i).model_dump() for i in result["items"]],
        "pagination": result["pagination"],
    }
    return SuccessResponse(success=True, data=data)

@router.get("/{candidate_ranking_id}", response_model=CandidateRankingRead)
async def get_ranking(
    candidate_ranking_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.get_ranking(db, candidate_ranking_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Ranking not found")
    return CandidateRankingRead.model_validate(obj)

@router.post("/", response_model=CandidateRankingRead, status_code=status.HTTP_201_CREATED)
async def create_ranking(
    payload: CandidateRankingCreate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_ranking(db, payload)
    return CandidateRankingRead.model_validate(obj)

@router.patch("/{candidate_ranking_id}", response_model=CandidateRankingRead)
async def update_ranking(
    candidate_ranking_id: int,
    payload: CandidateRankingUpdate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_ranking(db, candidate_ranking_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Ranking not found")
    return CandidateRankingRead.model_validate(obj)

@router.delete("/{candidate_ranking_id}", response_model=SuccessResponse)
async def delete_ranking(
    candidate_ranking_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_ranking(db, candidate_ranking_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Ranking not found")
    return SuccessResponse(success=True, message="Ranking deleted")
