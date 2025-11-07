# src/api/v1/endpoints/leave_requests.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave_request import (
    LeaveRequestCreate,
    LeaveRequestUpdate,
    LeaveRequestRead,
)
from src.models.leave import LeaveRequestStatusEnum

router = APIRouter(prefix="/leave-requests", tags=["Leave - Requests"])


@router.post(
    "/",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a leave request",
)
async def create_leave_request(
    payload: LeaveRequestCreate,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    req = await svc.create_leave_request(db, payload)
    return SuccessResponse(success=True, message="Leave request created", data=LeaveRequestRead.model_validate(req).model_dump())


@router.get(
    "/",
    response_model=SuccessResponse,
    summary="List leave requests",
)
async def list_leave_requests(
    employee_id: Optional[int] = Query(None),
    status_filter: Optional[LeaveRequestStatusEnum] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_leave_requests(db, employee_id=employee_id, status=status_filter)
    payload = [LeaveRequestRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/{leave_request_id}",
    response_model=SuccessResponse,
    summary="Update a leave request",
)
async def update_leave_request(
    leave_request_id: int = Path(...),
    payload: LeaveRequestUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    req = await svc.update_leave_request(db, leave_request_id, payload)
    if not req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return SuccessResponse(success=True, message="Leave request updated", data=LeaveRequestRead.model_validate(req).model_dump())


# --- Status transitions ---
@router.post(
    "/{leave_request_id}/approve",
    response_model=SuccessResponse,
    summary="Approve a leave request",
)
async def approve_leave_request(
    leave_request_id: int = Path(...),
    approver_id: Optional[int] = Query(None, description="Approver employee_id"),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    req = await svc.transition_request_status(db, leave_request_id, LeaveRequestStatusEnum.approved, approver_id)
    if not req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return SuccessResponse(success=True, message="Leave request approved", data=LeaveRequestRead.model_validate(req).model_dump())


@router.post(
    "/{leave_request_id}/reject",
    response_model=SuccessResponse,
    summary="Reject a leave request",
)
async def reject_leave_request(
    leave_request_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    req = await svc.transition_request_status(db, leave_request_id, LeaveRequestStatusEnum.rejected)
    if not req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return SuccessResponse(success=True, message="Leave request rejected", data=LeaveRequestRead.model_validate(req).model_dump())


@router.post(
    "/{leave_request_id}/cancel",
    response_model=SuccessResponse,
    summary="Cancel a leave request",
)
async def cancel_leave_request(
    leave_request_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    req = await svc.transition_request_status(db, leave_request_id, LeaveRequestStatusEnum.cancelled)
    if not req:
        raise HTTPException(status_code=404, detail="Leave request not found")
    return SuccessResponse(success=True, message="Leave request cancelled", data=LeaveRequestRead.model_validate(req).model_dump())
