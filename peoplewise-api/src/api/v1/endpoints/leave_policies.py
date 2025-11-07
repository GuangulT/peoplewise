# src/api/v1/endpoints/leave_policies.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.services.leave_service import LeaveService, get_leave_service
from src.schemas.base import SuccessResponse
from src.schemas.leave import LeavePolicyCreate, LeavePolicyUpdate, LeavePolicyRead

router = APIRouter(prefix="/leave-policies", tags=["Leave - Policies"])


@router.post(
    "/",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a leave policy",
)
async def create_leave_policy(
    payload: LeavePolicyCreate,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    policy = await svc.create_leave_policy(db, payload)
    return SuccessResponse(success=True, message="Leave policy created", data=LeavePolicyRead.model_validate(policy).model_dump())


@router.get(
    "/",
    response_model=SuccessResponse,
    summary="List leave policies",
)
async def list_leave_policies(
    leave_type_id: Optional[int] = Query(None, description="Filter by leave_type_id"),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
):
    items = await svc.list_leave_policies(db, leave_type_id=leave_type_id)
    payload = [LeavePolicyRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/{policy_id}",
    response_model=SuccessResponse,
    summary="Update a leave policy",
)
async def update_leave_policy(
    policy_id: int = Path(...),
    payload: LeavePolicyUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    policy = await svc.update_leave_policy(db, policy_id, payload)
    if not policy:
        raise HTTPException(status_code=404, detail="Leave policy not found")
    return SuccessResponse(success=True, message="Leave policy updated", data=LeavePolicyRead.model_validate(policy).model_dump())


@router.delete(
    "/{policy_id}",
    response_model=SuccessResponse,
    summary="Delete a leave policy",
)
async def delete_leave_policy(
    policy_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: LeaveService = Depends(get_leave_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_leave_policy(db, policy_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Leave policy not found")
    return SuccessResponse(success=True, message="Leave policy deleted")
