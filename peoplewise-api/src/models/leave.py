# src/models/leave.py
from __future__ import annotations

from datetime import date, datetime, timezone
from enum import Enum as PyEnum
from typing import Optional, List, Dict, Any

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    BigInteger,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base


# ----------------------------
# Enums
# ----------------------------
class AccrualUnitEnum(str, PyEnum):
    none = "none"
    monthly = "monthly"
    yearly = "yearly"


class LeaveRequestStatusEnum(str, PyEnum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    cancelled = "cancelled"


# ----------------------------
# Core Leave Tables
# ----------------------------
class LeaveType(Base):
    __tablename__ = "leave_type"

    leave_type_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(16), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    is_paid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    carryover_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    max_carryover_days: Mapped[Optional[float]] = mapped_column(Numeric(6, 2, asdecimal=True))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    policies: Mapped[List["LeavePolicy"]] = relationship(
        "LeavePolicy", back_populates="leave_type", cascade="all, delete-orphan"
    )
    balances: Mapped[List["EmployeeLeaveBalance"]] = relationship(
        "EmployeeLeaveBalance", back_populates="leave_type", cascade="all, delete-orphan"
    )
    requests: Mapped[List["LeaveRequest"]] = relationship(
        "LeaveRequest", back_populates="leave_type", cascade="all, delete-orphan"
    )


class LeavePolicy(Base):
    __tablename__ = "leave_policy"

    leave_policy_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_type.leave_type_id"), nullable=False, index=True)

    accrual_unit: Mapped[AccrualUnitEnum] = mapped_column(
        Enum(AccrualUnitEnum, name="accrual_unit_enum", native_enum=False, length=16),
        default=AccrualUnitEnum.monthly,
        nullable=False,
    )
    accrual_amount: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), default=0, nullable=False)
    accrual_prorated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    max_balance: Mapped[Optional[float]] = mapped_column(Numeric(6, 2, asdecimal=True))
    waiting_period_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[Optional[date]] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    leave_type: Mapped["LeaveType"] = relationship("LeaveType", back_populates="policies")


class EmployeeLeaveBalance(Base):
    __tablename__ = "employee_leave_balance"

    balance_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_type.leave_type_id"), nullable=False, index=True)

    balance_days: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), default=0, nullable=False)
    ytd_accrued: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), default=0, nullable=False)
    ytd_taken: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), default=0, nullable=False)

    last_accrual_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    leave_type: Mapped["LeaveType"] = relationship("LeaveType", back_populates="balances")

    __table_args__ = (UniqueConstraint("employee_id", "leave_type_id", name="uq_employee_leave_type"),)


class LeaveRequest(Base):
    __tablename__ = "leave_request"

    leave_request_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_type.leave_type_id"), nullable=False, index=True)

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)

    part_day: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)  # {"start":"AM","end":"PM"} or null
    days_requested: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(Text)

    # IMPORTANT: native PG enum type name is `leave_status`
    status: Mapped[LeaveRequestStatusEnum] = mapped_column(
        Enum(LeaveRequestStatusEnum, name="leave_status", native_enum=True),
        nullable=False,
        index=True,
    )

    approver_id: Mapped[Optional[int]] = mapped_column(ForeignKey("employee.employee_id"))
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    leave_type: Mapped["LeaveType"] = relationship("LeaveType", back_populates="requests")


# ----------------------------
# Holidays & Adjustments
# ----------------------------
class HolidayCalendar(Base):
    __tablename__ = "holiday_calendar"

    # DB uses bigint PK & unique (region_id, date), only created_at
    holiday_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    region_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("region.region_id"))
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    is_company_wide: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class LeaveEntitlementAdjustment(Base):
    __tablename__ = "leave_entitlement_adjustment"

    adjustment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    leave_type_id: Mapped[int] = mapped_column(ForeignKey("leave_type.leave_type_id"), nullable=False, index=True)
    delta_days: Mapped[float] = mapped_column(Numeric(6, 2, asdecimal=True), nullable=False)
    reason: Mapped[Optional[str]] = mapped_column(String(255))
    created_by_user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("fastapi_users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
