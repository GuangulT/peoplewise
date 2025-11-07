# src/schemas/leave_request.py
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Dict, Literal

from pydantic import BaseModel, Field, ConfigDict

from src.models.leave import LeaveRequestStatusEnum


class LeaveRequestBase(BaseModel):
    employee_id: int
    leave_type_id: int
    start_date: date
    end_date: date
    part_day: Optional[Dict[str, Literal["AM", "PM"]]] = None
    days_requested: Decimal = Field(..., ge=0)
    reason: Optional[str] = None


class LeaveRequestCreate(LeaveRequestBase):
    pass


class LeaveRequestUpdate(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    part_day: Optional[Dict[str, Literal["AM", "PM"]]] = None
    days_requested: Optional[Decimal] = Field(None, ge=0)
    reason: Optional[str] = None
    status: Optional[LeaveRequestStatusEnum] = None
    approver_id: Optional[int] = None


class LeaveRequestRead(LeaveRequestBase):
    leave_request_id: int
    status: LeaveRequestStatusEnum
    approver_id: Optional[int] = None
    approved_at: Optional[datetime] = None
    requested_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
