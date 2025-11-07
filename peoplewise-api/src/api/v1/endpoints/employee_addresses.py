from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.deps import get_current_active_user
from src.db.database import get_db
from src.models.fastapi_user import FastAPIUser
from src.schemas.base import SuccessResponse
from src.schemas.employee_address import (
    EmployeeAddressCreate,
    EmployeeAddressRead,
    EmployeeAddressUpdate,
)
from src.services.employee_address_service import (
    EmployeeAddressService,
    get_employee_address_service,
)

router = APIRouter()


@router.get(
    "/{employee_id}/addresses",
    response_model=SuccessResponse[list[EmployeeAddressRead]],
    summary="List addresses for employee",
)
async def list_employee_addresses(
    employee_id: int = Path(..., description="Employee ID"),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_by_employee(db, employee_id)
    return SuccessResponse[list[EmployeeAddressRead]](data=items)


@router.post(
    "/{employee_id}/addresses",
    response_model=SuccessResponse[EmployeeAddressRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create employee address",
)
async def create_employee_address(
    payload: EmployeeAddressCreate,
    employee_id: int = Path(..., description="Employee ID"),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create(db, employee_id, payload)
    return SuccessResponse[EmployeeAddressRead](data=obj, message="Address created")


@router.get(
    "/{employee_id}/addresses/{address_id}",
    response_model=SuccessResponse[EmployeeAddressRead],
    summary="Get employee address by ID",
)
async def get_employee_address(
    employee_id: int = Path(...),
    address_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.get(db, employee_id, address_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return SuccessResponse[EmployeeAddressRead](data=obj)


@router.patch(
    "/{employee_id}/addresses/{address_id}",
    response_model=SuccessResponse[EmployeeAddressRead],
    summary="Update employee address",
)
async def update_employee_address(
    payload: EmployeeAddressUpdate,
    employee_id: int = Path(...),
    address_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update(db, employee_id, address_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return SuccessResponse[EmployeeAddressRead](data=obj, message="Address updated")


@router.delete(
    "/{employee_id}/addresses/{address_id}",
    response_model=SuccessResponse[None],
    summary="Delete employee address",
)
async def delete_employee_address(
    employee_id: int = Path(...),
    address_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete(db, employee_id, address_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Address not found")
    return SuccessResponse[None](message="Address deleted")


@router.post(
    "/{employee_id}/addresses/{address_id}/make-primary",
    response_model=SuccessResponse[EmployeeAddressRead],
    summary="Set this address as primary",
)
async def make_primary_employee_address(
    employee_id: int = Path(...),
    address_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeAddressService = Depends(get_employee_address_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.make_primary(db, employee_id, address_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Address not found")
    return SuccessResponse[EmployeeAddressRead](data=obj, message="Primary address set")
