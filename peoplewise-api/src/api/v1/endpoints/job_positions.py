from __future__ import annotations
from fastapi import APIRouter, Depends, Query, status
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.pagination import PaginationParams, get_pagination_params
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.job_position import JobPositionResponse
from src.services.job_position_service import JobPositionService, get_job_position_service

router = APIRouter()

@router.get(
    "/",
    response_model=PaginatedResponse[JobPositionResponse],
    status_code=status.HTTP_200_OK,
    summary="List Job Positions (computed)"
)
async def list_job_positions_endpoint(
    department_id: Optional[int] = Query(None),
    job_id: Optional[int] = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
):
    items, page_info = await service.list_positions(
        db=db,
        pagination=pagination,
        department_id=department_id,
        job_id=job_id,
    )
    return PaginatedResponse[JobPositionResponse](
        data=PaginatedResponseData(items=items, pagination=page_info)
    )
