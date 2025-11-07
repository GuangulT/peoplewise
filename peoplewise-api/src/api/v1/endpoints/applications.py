from __future__ import annotations
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, Path, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.recruiting_service import RecruitingService, get_recruiting_service
from src.schemas.base import SuccessResponse
from src.schemas.recruiting import (
    ApplicationCreate, ApplicationUpdate, ApplicationRead,
    ApplicationResumeCreate, ApplicationResumeRead,
    ApplicationStageCreate, ApplicationStageUpdate, ApplicationStageRead
)

router = APIRouter(prefix="/applications", tags=["Applications"])

@router.get("/", response_model=SuccessResponse)
async def list_applications(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    opening_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    result = await svc.list_applications(db, opening_id=opening_id, search=search, page=page, limit=limit)
    data = {
        "items": [ApplicationRead.model_validate(i).model_dump() for i in result["items"]],
        "pagination": result["pagination"],
    }
    return SuccessResponse(success=True, data=data)

@router.get("/{application_id}", response_model=ApplicationRead)
async def get_application(
    application_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.get_application(db, application_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationRead.model_validate(obj)

@router.post("/", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_application(db, payload)
    return ApplicationRead.model_validate(obj)

@router.patch("/{application_id}", response_model=ApplicationRead)
async def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_application(db, application_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationRead.model_validate(obj)

@router.delete("/{application_id}", response_model=SuccessResponse)
async def delete_application(
    application_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_application(db, application_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Application not found")
    return SuccessResponse(success=True, message="Application deleted")

# Stages
@router.get("/{application_id}/stages", response_model=SuccessResponse)
async def list_stages(
    application_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_stages(db, application_id)
    payload = [ApplicationStageRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)

@router.post("/{application_id}/stages", response_model=ApplicationStageRead, status_code=status.HTTP_201_CREATED)
async def add_stage(
    application_id: int,
    payload: ApplicationStageCreate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.add_stage(db, application_id, payload)
    return ApplicationStageRead.model_validate(obj)

@router.patch("/{application_id}/stages/{stage_name}/{entered_at}", response_model=ApplicationStageRead)
async def update_stage(
    application_id: int,
    stage_name: str,
    entered_at: datetime,
    payload: ApplicationStageUpdate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_stage(db, application_id, stage_name, entered_at, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Stage not found")
    return ApplicationStageRead.model_validate(obj)

@router.delete("/{application_id}/stages/{stage_name}/{entered_at}", response_model=SuccessResponse)
async def delete_stage(
    application_id: int,
    stage_name: str,
    entered_at: datetime,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_stage(db, application_id, stage_name, entered_at)
    if not ok:
        raise HTTPException(status_code=404, detail="Stage not found")
    return SuccessResponse(success=True, message="Stage deleted")

# Resumes (metadata)
@router.get("/{application_id}/resumes", response_model=SuccessResponse)
async def list_resumes(
    application_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_resumes(db, application_id)
    payload = [ApplicationResumeRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)

@router.post("/{application_id}/resumes", response_model=ApplicationResumeRead, status_code=status.HTTP_201_CREATED)
async def add_resume(
    application_id: int,
    payload: ApplicationResumeCreate,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.add_resume(db, application_id, payload)
    return ApplicationResumeRead.model_validate(obj)

@router.delete("/{application_id}/resumes/{resume_id}", response_model=SuccessResponse)
async def delete_resume(
    application_id: int,
    resume_id: int,
    db: AsyncSession = Depends(get_db),
    svc: RecruitingService = Depends(get_recruiting_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_resume(db, application_id, resume_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Resume not found")
    return SuccessResponse(success=True, message="Resume deleted")
