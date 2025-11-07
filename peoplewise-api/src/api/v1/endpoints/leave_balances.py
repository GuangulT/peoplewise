# src/api/v1/endpoints/leave_balances.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import date

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave import EmployeeLeaveBalanceRead, EmployeeLeaveBalanceUpdate

router = APIRouter(prefix="/leave-balances", tags=["Leave - Balances"])


@router.get(
    "/{employee_id}",
    response_model=SuccessResponse,
    summary="List balances for an employee",
)
async def list_balances_for_employee(
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_balances_for_employee(db, employee_id)
    payload = [EmployeeLeaveBalanceRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/{balance_id}",
    response_model=SuccessResponse,
    summary="Update an employee leave balance",
)
async def update_balance(
    balance_id: int = Path(...),
    payload: EmployeeLeaveBalanceUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    bal = await svc.update_balance(db, balance_id, payload)
    if not bal:
        raise HTTPException(status_code=404, detail="Balance not found")
    return SuccessResponse(success=True, message="Balance updated", data=EmployeeLeaveBalanceRead.model_validate(bal).model_dump())


@router.post(
    "/{employee_id}/accrue/{leave_type_id}",
    response_model=SuccessResponse,
    summary="Accrue balance for employee & leave type (simple accrual)",
)
async def accrue_for_employee_type(
    employee_id: int = Path(...),
    leave_type_id: int = Path(...),
    as_of: Optional[date] = Query(None, description="Accrual date (defaults to today)"),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    from datetime import date as _date
    as_of = as_of or _date.today()
    bal = await svc.accrue_for_employee_type(db, employee_id, leave_type_id, as_of)
    return SuccessResponse(success=True, message="Accrual applied", data=EmployeeLeaveBalanceRead.model_validate(bal).model_dump())
