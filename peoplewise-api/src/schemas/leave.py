# src/schemas/leave.py
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from src.models.leave import AccrualUnitEnum


# --- LeaveType ---
class LeaveTypeBase(BaseModel):
    code: str = Field(..., max_length=16)
    name: str = Field(..., max_length=100)
    is_paid: bool = True
    requires_approval: bool = True
    carryover_allowed: bool = False
    max_carryover_days: Optional[Decimal] = Field(None, ge=0, le=999)


class LeaveTypeCreate(LeaveTypeBase): ...
class LeaveTypeUpdate(BaseModel):
    code: Optional[str] = Field(None, max_length=16)
    name: Optional[str] = Field(None, max_length=100)
    is_paid: Optional[bool] = None
    requires_approval: Optional[bool] = None
    carryover_allowed: Optional[bool] = None
    max_carryover_days: Optional[Decimal] = Field(None, ge=0, le=999)

class LeaveTypeRead(LeaveTypeBase):
    leave_type_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- LeavePolicy ---
class LeavePolicyBase(BaseModel):
    leave_type_id: int
    accrual_unit: AccrualUnitEnum = AccrualUnitEnum.monthly
    accrual_amount: Decimal = Decimal("0.00")
    accrual_prorated: bool = True
    max_balance: Optional[Decimal] = Field(None, ge=0)
    waiting_period_days: int = 0
    effective_from: date
    effective_to: Optional[date] = None

class LeavePolicyCreate(LeavePolicyBase): ...
class LeavePolicyUpdate(BaseModel):
    accrual_unit: Optional[AccrualUnitEnum] = None
    accrual_amount: Optional[Decimal] = Field(None, ge=0)
    accrual_prorated: Optional[bool] = None
    max_balance: Optional[Decimal] = Field(None, ge=0)
    waiting_period_days: Optional[int] = Field(None, ge=0)
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

class LeavePolicyRead(LeavePolicyBase):
    leave_policy_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- EmployeeLeaveBalance ---
class EmployeeLeaveBalanceBase(BaseModel):
    employee_id: int
    leave_type_id: int
    balance_days: Decimal = Decimal("0.00")
    ytd_accrued: Decimal = Decimal("0.00")
    ytd_taken: Decimal = Decimal("0.00")

class EmployeeLeaveBalanceCreate(EmployeeLeaveBalanceBase): ...
class EmployeeLeaveBalanceUpdate(BaseModel):
    balance_days: Optional[Decimal] = None
    ytd_accrued: Optional[Decimal] = None
    ytd_taken: Optional[Decimal] = None

class EmployeeLeaveBalanceRead(EmployeeLeaveBalanceBase):
    balance_id: int
    last_accrual_at: Optional[datetime] = None
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Holidays (DB has only created_at) ---
class HolidayCalendarBase(BaseModel):
    region_id: Optional[int] = None
    date: date
    name: str
    is_company_wide: bool = True

class HolidayCalendarCreate(HolidayCalendarBase): ...
class HolidayCalendarUpdate(BaseModel):
    region_id: Optional[int] = None
    date: Optional[date] = None
    name: Optional[str] = None
    is_company_wide: Optional[bool] = None

class HolidayCalendarRead(HolidayCalendarBase):
    holiday_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Entitlement Adjustments (assume created_at only) ---
class LeaveEntitlementAdjustmentBase(BaseModel):
    employee_id: int
    leave_type_id: int
    delta_days: Decimal
    reason: Optional[str] = Field(None, max_length=255)
    created_by_user_id: Optional[int] = None

class LeaveEntitlementAdjustmentCreate(LeaveEntitlementAdjustmentBase): ...

class LeaveEntitlementAdjustmentRead(LeaveEntitlementAdjustmentBase):
    adjustment_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
