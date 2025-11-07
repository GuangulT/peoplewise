# src/schemas/salary.py
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Dict, List

from pydantic import BaseModel, Field, ConfigDict


# --- Salary ---
class SalaryBase(BaseModel):
    employee_id: int
    amount: Decimal = Field(..., ge=0)
    effective_date: date


class SalaryCreate(SalaryBase):
    pass


class SalaryUpdate(BaseModel):
    employee_id: Optional[int] = None
    amount: Optional[Decimal] = Field(None, ge=0)
    effective_date: Optional[date] = None


class SalaryRead(SalaryBase):
    salary_id: int
    model_config = ConfigDict(from_attributes=True)


# --- Allowance ---
class SalaryAllowanceBase(BaseModel):
    employee_id: int
    name: str
    amount: Decimal = Field(..., ge=0)
    currency: str = Field("USD", min_length=3, max_length=3)
    effective_from: date
    effective_to: Optional[date] = None


class SalaryAllowanceCreate(SalaryAllowanceBase):
    pass


class SalaryAllowanceUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None


class SalaryAllowanceRead(SalaryAllowanceBase):
    allowance_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Deduction ---
class SalaryDeductionBase(BaseModel):
    employee_id: int
    name: str
    amount: Decimal = Field(..., ge=0)
    currency: str = Field("USD", min_length=3, max_length=3)
    effective_from: date
    effective_to: Optional[date] = None


class SalaryDeductionCreate(SalaryDeductionBase):
    pass


class SalaryDeductionUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[Decimal] = Field(None, ge=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None


class SalaryDeductionRead(SalaryDeductionBase):
    deduction_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Effective comp (read-only response) ---
class MoneyItem(BaseModel):
    name: str
    amount: Decimal
    currency: str


class EffectiveCompRead(BaseModel):
    employee_id: int
    on_date: date
    base_salary: Decimal
    allowances: List[MoneyItem]
    deductions: List[MoneyItem]
    totals_by_currency: Dict[str, Decimal]
    # If you prefer, you can also include a 'net_usd' when all items are USD.
