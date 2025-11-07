from fastapi import APIRouter, Depends, Path, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.hr_case import HRCaseCreate, HRCaseUpdate, HRCaseRead
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.base import SuccessResponse
from src.core.pagination import PaginationParams, get_pagination_params
from src.models.hr_case import HRCaseStatusEnum
from src.services.hr_case_service import HRCaseService, get_hr_case_service

router = APIRouter()

@router.post("/", response_model=SuccessResponse[HRCaseRead], status_code=status.HTTP_201_CREATED)
async def create_hr_case(
    payload: HRCaseCreate,
    db: AsyncSession = Depends(get_db),
    service: HRCaseService = Depends(get_hr_case_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await service.create(db, payload)
    return SuccessResponse(data=created, message="HR case created.")

@router.get("/", response_model=PaginatedResponse[HRCaseRead])
async def list_hr_cases(
    status_filter: Optional[HRCaseStatusEnum] = Query(None, alias="status"),
    employee_id: Optional[int] = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
    service: HRCaseService = Depends(get_hr_case_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    items, page_info = await service.list(db, pagination, status_filter, employee_id)
    return PaginatedResponse(data=PaginatedResponseData(items=items, pagination=page_info))

@router.get("/{case_id}", response_model=SuccessResponse[HRCaseRead])
async def get_hr_case(
    case_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: HRCaseService = Depends(get_hr_case_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await service.get(db, case_id)
    if not obj:
        raise HTTPException(status_code=404, detail="HR case not found.")
    return SuccessResponse(data=obj)

@router.patch("/{case_id}", response_model=SuccessResponse[HRCaseRead])
async def update_hr_case(
    payload: HRCaseUpdate,
    case_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: HRCaseService = Depends(get_hr_case_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await service.update(db, case_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="HR case not found.")
    return SuccessResponse(data=updated, message="HR case updated.")

@router.delete("/{case_id}", response_model=SuccessResponse[None])
async def delete_hr_case(
    case_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: HRCaseService = Depends(get_hr_case_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await service.delete(db, case_id)
    if not ok:
        raise HTTPException(status_code=404, detail="HR case not found.")
    return SuccessResponse(message="HR case deleted.")
