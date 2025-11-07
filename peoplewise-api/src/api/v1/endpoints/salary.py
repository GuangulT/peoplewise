# src/api/v1/endpoints/salary.py
from __future__ import annotations

from datetime import date as _date
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.base import SuccessResponse
from src.schemas.salary import (
    SalaryCreate, SalaryUpdate, SalaryRead,
    SalaryAllowanceCreate, SalaryAllowanceUpdate, SalaryAllowanceRead,
    SalaryDeductionCreate, SalaryDeductionUpdate, SalaryDeductionRead,
    MoneyItem,
)
from src.services.salary_service import SalaryService, get_salary_service

router = APIRouter(prefix="/salaries", tags=["Salaries"])


# --------- Salary CRUD ---------
@router.post(
    "/",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a salary row",
)
async def create_salary(
    payload: SalaryCreate,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_salary(db, payload)
    return SuccessResponse(success=True, message="Salary created", data=SalaryRead.model_validate(obj).model_dump())


@router.get(
    "/",
    response_model=SuccessResponse,
    summary="List salaries (filterable)",
)
async def list_salaries(
    employee_id: Optional[int] = Query(None),
    date_from: Optional[_date] = Query(None),
    date_to: Optional[_date] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_salaries(db, employee_id=employee_id, date_from=date_from, date_to=date_to)
    payload = [SalaryRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.get(
    "/{employee_id}/latest",
    response_model=SuccessResponse,
    summary="Get latest salary for an employee",
)
async def latest_salary(
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.get_latest_salary(db, employee_id)
    if not obj:
        raise HTTPException(status_code=404, detail="No salary found for employee")
    return SuccessResponse(success=True, data=SalaryRead.model_validate(obj).model_dump())


@router.patch(
    "/{salary_id}",
    response_model=SuccessResponse,
    summary="Update a salary row",
)
async def update_salary(
    salary_id: int = Path(...),
    payload: SalaryUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_salary(db, salary_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Salary not found")
    return SuccessResponse(success=True, message="Salary updated", data=SalaryRead.model_validate(obj).model_dump())


@router.delete(
    "/{salary_id}",
    response_model=SuccessResponse,
    summary="Delete a salary row",
)
async def delete_salary(
    salary_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_salary(db, salary_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Salary not found")
    return SuccessResponse(success=True, message="Salary deleted")


# --------- Allowances ---------
@router.post(
    "/allowances",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an allowance",
)
async def create_allowance(
    payload: SalaryAllowanceCreate,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_allowance(db, payload)
    return SuccessResponse(success=True, message="Allowance created", data=SalaryAllowanceRead.model_validate(obj).model_dump())


@router.get(
    "/allowances",
    response_model=SuccessResponse,
    summary="List allowances",
)
async def list_allowances(
    employee_id: Optional[int] = Query(None),
    active_on: Optional[_date] = Query(None, description="Return only allowances active on this date"),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_allowances(db, employee_id=employee_id, active_on=active_on)
    payload = [SalaryAllowanceRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/allowances/{allowance_id}",
    response_model=SuccessResponse,
    summary="Update an allowance",
)
async def update_allowance(
    allowance_id: int = Path(...),
    payload: SalaryAllowanceUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_allowance(db, allowance_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Allowance not found")
    return SuccessResponse(success=True, message="Allowance updated", data=SalaryAllowanceRead.model_validate(obj).model_dump())


@router.delete(
    "/allowances/{allowance_id}",
    response_model=SuccessResponse,
    summary="Delete an allowance",
)
async def delete_allowance(
    allowance_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_allowance(db, allowance_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Allowance not found")
    return SuccessResponse(success=True, message="Allowance deleted")


# --------- Deductions ---------
@router.post(
    "/deductions",
    response_model=SuccessResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a deduction",
)
async def create_deduction(
    payload: SalaryDeductionCreate,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.create_deduction(db, payload)
    return SuccessResponse(success=True, message="Deduction created", data=SalaryDeductionRead.model_validate(obj).model_dump())


@router.get(
    "/deductions",
    response_model=SuccessResponse,
    summary="List deductions",
)
async def list_deductions(
    employee_id: Optional[int] = Query(None),
    active_on: Optional[_date] = Query(None, description="Return only deductions active on this date"),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_deductions(db, employee_id=employee_id, active_on=active_on)
    payload = [SalaryDeductionRead.model_validate(i).model_dump() for i in items]
    return SuccessResponse(success=True, data=payload)


@router.patch(
    "/deductions/{deduction_id}",
    response_model=SuccessResponse,
    summary="Update a deduction",
)
async def update_deduction(
    deduction_id: int = Path(...),
    payload: SalaryDeductionUpdate = ...,
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    obj = await svc.update_deduction(db, deduction_id, payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Deduction not found")
    return SuccessResponse(success=True, message="Deduction updated", data=SalaryDeductionRead.model_validate(obj).model_dump())


@router.delete(
    "/deductions/{deduction_id}",
    response_model=SuccessResponse,
    summary="Delete a deduction",
)
async def delete_deduction(
    deduction_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete_deduction(db, deduction_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Deduction not found")
    return SuccessResponse(success=True, message="Deduction deleted")


# --------- Effective Compensation Summary ---------
@router.get(
    "/{employee_id}/effective",
    response_model=SuccessResponse,
    summary="Effective compensation on a date (base + allowances - deductions)",
)
async def effective_comp(
    employee_id: int = Path(...),
    on: _date = Query(..., description="Date to evaluate compensation on (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db),
    svc: SalaryService = Depends(get_salary_service),
    _user: FastAPIUser = Depends(get_current_active_user),
):
    base, allows, deducts, totals = await svc.effective_comp(db, employee_id, on)

    base_amt = str(base.amount) if base else "0.00"
    allowances_payload = [{"name": a.name, "amount": str(a.amount), "currency": a.currency.strip()} for a in allows]
    deductions_payload = [{"name": d.name, "amount": str(d.amount), "currency": d.currency.strip()} for d in deducts]
    totals_payload = {k: str(v) for k, v in totals.items()}

    data = {
        "employee_id": employee_id,
        "on_date": str(on),
        "base_salary": base_amt,
        "allowances": allowances_payload,
        "deductions": deductions_payload,
        "totals_by_currency": totals_payload,
    }
    return SuccessResponse(success=True, data=data)
