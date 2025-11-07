# src/api/v1/endpoints/leave_adjustments.py
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from sqlalchemy import select

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave import LeaveEntitlementAdjustmentCreate, LeaveEntitlementAdjustmentRead
from src.models.leave import LeaveEntitlementAdjustment

router = APIRouter(prefix="/leave-adjustments", tags=["Leave - Entitlement Adjustments"])


@router.post(
    "/",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an entitlement adjustment",
)
async def create_adjustment(
    payload: LeaveEntitlementAdjustmentCreate,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    user: FastAPIUser = Depends(get_current_active_user),
):
    if payload.created_by_user_id is None:
        payload.created_by_user_id = user.id  # type: ignore
    adj, _bal = await svc.create_adjustment(db, payload)
    return SuccessResponse(
        success=True,
        message="Adjustment created and balance updated",
        data=LeaveEntitlementAdjustmentRead.model_validate(adj).model_dump(),
    )


@router.get(
    "/",
    response_model=SuccessResponse,
    summary="List entitlement adjustments",
)
async def list_adjustments(
    employee_id: Optional[int] = Query(None),
    leave_type_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(LeaveEntitlementAdjustment).order_by(LeaveEntitlementAdjustment.created_at.desc())
    if employee_id is not None:
        stmt = stmt.where(LeaveEntitlementAdjustment.employee_id == employee_id)
    if leave_type_id is not None:
        stmt = stmt.where(LeaveEntitlementAdjustment.leave_type_id == leave_type_id)
    res = await db.execute(stmt)
    items = list(res.scalars().all())
    payload = [LeaveEntitlementAdjustmentRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)
