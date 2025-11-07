from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.pagination import PaginationParams, get_pagination_params
from src.core.sorting import SortingParams, get_sorting_params
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.job_title import JobCreate, JobRead, JobUpdate
from src.services.job_service import JobService, get_job_service

router = APIRouter()

@router.post("/", response_model=JobRead, status_code=status.HTTP_201_CREATED, summary="Create Job Title")
async def create_job_title(
    payload: JobCreate,
    db: AsyncSession = Depends(get_db),
    service: JobService = Depends(get_job_service),
):
    return await service.create_job(db, payload)

@router.get("/{job_id}", response_model=JobRead, summary="Get Job Title by ID")
async def get_job_title(
    job_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: JobService = Depends(get_job_service),
):
    obj = await service.get_job(db, job_id)
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return obj

@router.get("/", response_model=PaginatedResponse[JobRead], summary="List Job Titles")
async def list_job_titles(
    pay_grade_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None, description="Search in title/description"),
    pagination: PaginationParams = Depends(get_pagination_params),
    sorting: SortingParams = Depends(get_sorting_params),
    db: AsyncSession = Depends(get_db),
    service: JobService = Depends(get_job_service),
):
    items, page_info = await service.list_jobs(db, pagination, sorting, pay_grade_id, search)
    return PaginatedResponse[JobRead](data=PaginatedResponseData(items=items, pagination=page_info))

@router.patch("/{job_id}", response_model=JobRead, summary="Update Job Title")
async def update_job_title(
    job_id: int,
    payload: JobUpdate,
    db: AsyncSession = Depends(get_db),
    service: JobService = Depends(get_job_service),
):
    obj = await service.update_job(db, job_id, payload)
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return obj

@router.delete("/{job_id}", response_model=dict, summary="Delete Job Title")
async def delete_job_title(
    job_id: int,
    db: AsyncSession = Depends(get_db),
    service: JobService = Depends(get_job_service),
):
    ok = await service.delete_job(db, job_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return {"success": True, "message": "Job deleted"}
