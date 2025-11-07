# src/services/leave_service.py
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy import desc, select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.leave import (
    AccrualUnitEnum,
    LeaveType,
    LeavePolicy,
    EmployeeLeaveBalance,
    LeaveRequest,
    LeaveRequestStatusEnum,
    HolidayCalendar,
    LeaveEntitlementAdjustment,
)
from src.schemas.leave import (
    LeaveTypeCreate,
    LeaveTypeUpdate,
    LeavePolicyCreate,
    LeavePolicyUpdate,
    EmployeeLeaveBalanceUpdate,
    HolidayCalendarCreate,
    HolidayCalendarUpdate,
    LeaveEntitlementAdjustmentCreate,
)
from src.schemas.leave_request import LeaveRequestCreate, LeaveRequestUpdate


class LeaveService:
    # ----------------------------
    # Leave Type
    # ----------------------------
    async def create_leave_type(self, db: AsyncSession, data: LeaveTypeCreate) -> LeaveType:
        obj = LeaveType(**data.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_leave_type(self, db: AsyncSession, leave_type_id: int, data: LeaveTypeUpdate) -> Optional[LeaveType]:
        obj = await db.get(LeaveType, leave_type_id)
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def list_leave_types(self, db: AsyncSession) -> List[LeaveType]:
        res = await db.execute(select(LeaveType).order_by(LeaveType.code.asc()))
        return list(res.scalars().all())

    async def delete_leave_type(self, db: AsyncSession, leave_type_id: int) -> bool:
        res = await db.execute(delete(LeaveType).where(LeaveType.leave_type_id == leave_type_id))
        return (res.rowcount or 0) > 0

    # ----------------------------
    # Leave Policy
    # ----------------------------
    async def create_leave_policy(self, db: AsyncSession, data: LeavePolicyCreate) -> LeavePolicy:
        obj = LeavePolicy(**data.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_leave_policy(self, db: AsyncSession, policy_id: int, data: LeavePolicyUpdate) -> Optional[LeavePolicy]:
        obj = await db.get(LeavePolicy, policy_id)
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def list_leave_policies(self, db: AsyncSession, leave_type_id: Optional[int] = None) -> List[LeavePolicy]:
        stmt = select(LeavePolicy).order_by(LeavePolicy.effective_from.desc())
        if leave_type_id:
            stmt = stmt.where(LeavePolicy.leave_type_id == leave_type_id)
        res = await db.execute(stmt)
        return list(res.scalars().all())

    async def delete_leave_policy(self, db: AsyncSession, policy_id: int) -> bool:
        res = await db.execute(delete(LeavePolicy).where(LeavePolicy.leave_policy_id == policy_id))
        return (res.rowcount or 0) > 0

    # ----------------------------
    # Balances
    # ----------------------------
    async def get_or_init_balance(self, db: AsyncSession, employee_id: int, leave_type_id: int) -> EmployeeLeaveBalance:
        stmt = select(EmployeeLeaveBalance).where(
            EmployeeLeaveBalance.employee_id == employee_id,
            EmployeeLeaveBalance.leave_type_id == leave_type_id,
        )
        res = await db.execute(stmt)
        bal = res.scalar_one_or_none()
        if bal:
            return bal
        bal = EmployeeLeaveBalance(
            employee_id=employee_id,
            leave_type_id=leave_type_id,
            balance_days=Decimal("0.00"),
            ytd_accrued=Decimal("0.00"),
            ytd_taken=Decimal("0.00"),
            last_accrual_at=None,
        )
        db.add(bal)
        await db.flush()
        await db.refresh(bal)
        return bal

    async def update_balance(
        self, db: AsyncSession, balance_id: int, data: EmployeeLeaveBalanceUpdate
    ) -> Optional[EmployeeLeaveBalance]:
        obj = await db.get(EmployeeLeaveBalance, balance_id)
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        obj.updated_at = datetime.now(timezone.utc)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def list_balances_for_employee(self, db: AsyncSession, employee_id: int) -> List[EmployeeLeaveBalance]:
        res = await db.execute(
            select(EmployeeLeaveBalance)
            .where(EmployeeLeaveBalance.employee_id == employee_id)
            .order_by(EmployeeLeaveBalance.leave_type_id.asc())
        )
        return list(res.scalars().all())

    # ----------------------------
    # Accrual (simple demo logic)
    # ----------------------------
    async def accrue_for_employee_type(
        self, db: AsyncSession, employee_id: int, leave_type_id: int, as_of: date
    ) -> EmployeeLeaveBalance:
        """
        Simple example: pick the most recent active policy by date and add its accrual_amount.
        Waiting period & proration kept minimal for now.
        """
        stmt = (
            select(LeavePolicy)
            .where(
                LeavePolicy.leave_type_id == leave_type_id,
                LeavePolicy.effective_from <= as_of,
                (LeavePolicy.effective_to.is_(None)) | (LeavePolicy.effective_to >= as_of),
                LeavePolicy.accrual_unit != AccrualUnitEnum.none,
            )
            .order_by(LeavePolicy.effective_from.desc())
            .limit(1)
        )
        res = await db.execute(stmt)
        policy = res.scalar_one_or_none()

        bal = await self.get_or_init_balance(db, employee_id, leave_type_id)
        if not policy:
            return bal

        add = Decimal(str(policy.accrual_amount or 0))
        new_balance = Decimal(str(bal.balance_days)) + add

        if policy.max_balance is not None:
            max_b = Decimal(str(policy.max_balance))
            if new_balance > max_b:
                new_balance = max_b

        bal.balance_days = new_balance
        bal.ytd_accrued = Decimal(str(bal.ytd_accrued)) + add
        bal.last_accrual_at = datetime.now(timezone.utc)
        await db.flush()
        await db.refresh(bal)
        return bal

    # ----------------------------
    # Requests
    # ----------------------------
    async def create_leave_request(self, db: AsyncSession, data: LeaveRequestCreate) -> LeaveRequest:
        obj = LeaveRequest(**data.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_leave_request(
        self, db: AsyncSession, leave_request_id: int, data: LeaveRequestUpdate
    ) -> Optional[LeaveRequest]:
        obj = await db.get(LeaveRequest, leave_request_id)
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        obj.updated_at = datetime.now(timezone.utc)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def transition_request_status(
        self,
        db: AsyncSession,
        leave_request_id: int,
        new_status: LeaveRequestStatusEnum,
        approver_id: Optional[int] = None,
    ) -> Optional[LeaveRequest]:
        obj = await db.get(LeaveRequest, leave_request_id)
        if not obj:
            return None
        obj.status = new_status
        if new_status == LeaveRequestStatusEnum.approved:
            obj.approver_id = approver_id
            obj.approved_at = datetime.now(timezone.utc)
        obj.updated_at = datetime.now(timezone.utc)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def list_leave_requests(
        self,
        db: AsyncSession,
        employee_id: Optional[int] = None,
        status: Optional[LeaveRequestStatusEnum] = None,
    ) -> List[LeaveRequest]:
        stmt = select(LeaveRequest).order_by(desc(LeaveRequest.requested_at))
        if employee_id is not None:
            stmt = stmt.where(LeaveRequest.employee_id == employee_id)
        if status is not None:
            stmt = stmt.where(LeaveRequest.status == status)
        res = await db.execute(stmt)
        return list(res.scalars().all())

    # ----------------------------
    # Holidays
    # ----------------------------
    async def create_holiday(self, db: AsyncSession, data: HolidayCalendarCreate) -> HolidayCalendar:
        obj = HolidayCalendar(**data.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_holiday(
        self, db: AsyncSession, holiday_id: int, data: HolidayCalendarUpdate
    ) -> Optional[HolidayCalendar]:
        obj = await db.get(HolidayCalendar, holiday_id)
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def list_holidays(self, db: AsyncSession, region_id: Optional[int] = None) -> List[HolidayCalendar]:
        stmt = select(HolidayCalendar).order_by(HolidayCalendar.date.asc())
        if region_id is not None:
            stmt = stmt.where(HolidayCalendar.region_id == region_id)
        res = await db.execute(stmt)
        return list(res.scalars().all())

    async def delete_holiday(self, db: AsyncSession, holiday_id: int) -> bool:
        res = await db.execute(delete(HolidayCalendar).where(HolidayCalendar.holiday_id == holiday_id))
        return (res.rowcount or 0) > 0

    # ----------------------------
    # Entitlement Adjustments
    # ----------------------------
    async def create_adjustment(
        self, db: AsyncSession, data: LeaveEntitlementAdjustmentCreate
    ) -> Tuple[LeaveEntitlementAdjustment, EmployeeLeaveBalance]:
        adj = LeaveEntitlementAdjustment(**data.model_dump())
        db.add(adj)

        bal = await self.get_or_init_balance(db, data.employee_id, data.leave_type_id)
        bal.balance_days = Decimal(str(bal.balance_days)) + Decimal(str(data.delta_days))
        await db.flush()
        await db.refresh(adj)
        await db.refresh(bal)
        return adj, bal


# Dependency
def get_leave_service() -> LeaveService:
    return LeaveService()
