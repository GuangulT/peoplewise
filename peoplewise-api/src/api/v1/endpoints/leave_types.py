from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave import LeaveTypeCreate, LeaveTypeRead

router = APIRouter(prefix="/leave-types", tags=["Leave - Types"])


@router.get("/", response_model=SuccessResponse, summary="List leave types")
async def list_leave_types(
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
):
    items = await svc.list_leave_types(db)
    payload = [LeaveTypeRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.post("/", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED, summary="Create a leave type")
async def create_leave_type(
    payload: LeaveTypeCreate,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_leave_type(db, payload)
    return SuccessResponse(success=True, message="Leave type created", data=LeaveTypeRead.model_validate(obj).model_dump())
