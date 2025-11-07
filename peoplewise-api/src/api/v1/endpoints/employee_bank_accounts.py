from __future__ import annotations
from fastapi import APIRouter, Depends, Path, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.base import SuccessResponse
from src.schemas.employee_experience import (
    BankAccountCreate, BankAccountUpdate, BankAccountRead
)
from src.services.employee_bank_account_service import (
    EmployeeBankAccountService, get_employee_bank_account_service
)

router = APIRouter()

@router.get(
    "/{employee_id}/bank-accounts",
    response_model=SuccessResponse[list[BankAccountRead]],
    summary="List bank accounts for an employee",
)
async def list_employee_bank_accounts(
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_by_employee(db, employee_id)
    return SuccessResponse(data=items)

@router.post(
    "/{employee_id}/bank-accounts",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[BankAccountRead],
    summary="Create bank account",
)
async def create_employee_bank_account(
    payload: BankAccountCreate,
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await svc.create(db, employee_id, payload)
    return SuccessResponse(data=created, message="Bank account created.")

@router.get(
    "/{employee_id}/bank-accounts/{bank_account_id}",
    response_model=SuccessResponse[BankAccountRead],
    summary="Get bank account",
)
async def get_employee_bank_account(
    employee_id: int = Path(...),
    bank_account_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    item = await svc.get(db, employee_id, bank_account_id)
    if not item:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return SuccessResponse(data=item)

@router.patch(
    "/{employee_id}/bank-accounts/{bank_account_id}",
    response_model=SuccessResponse[BankAccountRead],
    summary="Update bank account",
)
async def update_employee_bank_account(
    payload: BankAccountUpdate,
    employee_id: int = Path(...),
    bank_account_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await svc.update(db, employee_id, bank_account_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return SuccessResponse(data=updated, message="Bank account updated.")

@router.delete(
    "/{employee_id}/bank-accounts/{bank_account_id}",
    response_model=SuccessResponse[None],
    summary="Delete bank account",
)
async def delete_employee_bank_account(
    employee_id: int = Path(...),
    bank_account_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete(db, employee_id, bank_account_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return SuccessResponse(message="Bank account deleted.")

@router.post(
    "/{employee_id}/bank-accounts/{bank_account_id}/make-primary",
    response_model=SuccessResponse[BankAccountRead],
    summary="Set bank account as primary",
)
async def set_primary_employee_bank_account(
    employee_id: int = Path(...),
    bank_account_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeBankAccountService = Depends(get_employee_bank_account_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    item = await svc.set_primary(db, employee_id, bank_account_id)
    if not item:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return SuccessResponse(data=item, message="Primary bank account updated.")
