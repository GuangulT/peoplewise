# src/api/v1/endpoints/holidays.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave import (
    HolidayCalendarCreate,
    HolidayCalendarUpdate,
    HolidayCalendarRead,
)

router = APIRouter(prefix="/holidays", tags=["Leave - Holidays"])


@router.post(
    "/",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a holiday",
)
async def create_holiday(
    payload: HolidayCalendarCreate,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_holiday(db, payload)
    return SuccessResponse(success=True, message="Holiday created", data=HolidayCalendarRead.model_validate(obj).model_dump())


@router.get(
    "/",
    response_model=SuccessResponse,
    summary="List holidays",
)
async def list_holidays(
    region_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
):
    items = await svc.list_holidays(db, region_id=region_id)
    payload = [HolidayCalendarRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/{holiday_id}",
    response_model=SuccessResponse,
    summary="Update a holiday",
)
async def update_holiday(
    holiday_id: int = Path(...),
    payload: HolidayCalendarUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_holiday(db, holiday_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Holiday not found")
    return SuccessResponse(success=True, message="Holiday updated", data=HolidayCalendarRead.model_validate(obj).model_dump())


@router.delete(
    "/{holiday_id}",
    response_model=SuccessResponse,
    summary="Delete a holiday",
)
async def delete_holiday(
    holiday_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_holiday(db, holiday_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Holiday not found")
    return SuccessResponse(success=True, message="Holiday deleted")
