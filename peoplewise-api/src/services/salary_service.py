# src/services/salary_service.py
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.salary import (
    SalaryRow,
    SalaryAllowanceRow,
    SalaryDeductionRow,
)
from src.schemas.salary import (
    SalaryCreate, SalaryUpdate,
    SalaryAllowanceCreate, SalaryAllowanceUpdate,
    SalaryDeductionCreate, SalaryDeductionUpdate,
)


class SalaryService:
    # --------- Salary ----------
    async def create_salary(self, db: AsyncSession, payload: SalaryCreate) -> SalaryRow:
        obj = SalaryRow(**payload.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_salary(self, db: AsyncSession, salary_id: int, payload: SalaryUpdate) -> Optional[SalaryRow]:
        obj = await db.get(SalaryRow, salary_id)
        if not obj:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def delete_salary(self, db: AsyncSession, salary_id: int) -> bool:
        res = await db.execute(delete(SalaryRow).where(SalaryRow.salary_id == salary_id))
        return (res.rowcount or 0) > 0

    async def list_salaries(
        self,
        db: AsyncSession,
        employee_id: Optional[int] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> List[SalaryRow]:
        stmt = select(SalaryRow)
        if employee_id is not None:
            stmt = stmt.where(SalaryRow.employee_id == employee_id)
        if date_from is not None:
            stmt = stmt.where(SalaryRow.effective_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(SalaryRow.effective_date <= date_to)
        stmt = stmt.order_by(SalaryRow.employee_id.asc(), SalaryRow.effective_date.desc())
        res = await db.execute(stmt)
        return list(res.scalars().all())

    async def get_latest_salary(self, db: AsyncSession, employee_id: int) -> Optional[SalaryRow]:
        stmt = (
            select(SalaryRow)
            .where(SalaryRow.employee_id == employee_id)
            .order_by(SalaryRow.effective_date.desc())
            .limit(1)
        )
        res = await db.execute(stmt)
        return res.scalar_one_or_none()

    # --------- Allowances ----------
    async def create_allowance(self, db: AsyncSession, payload: SalaryAllowanceCreate) -> SalaryAllowanceRow:
        obj = SalaryAllowanceRow(**payload.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_allowance(self, db: AsyncSession, allowance_id: int, payload: SalaryAllowanceUpdate) -> Optional[SalaryAllowanceRow]:
        obj = await db.get(SalaryAllowanceRow, allowance_id)
        if not obj:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def delete_allowance(self, db: AsyncSession, allowance_id: int) -> bool:
        res = await db.execute(delete(SalaryAllowanceRow).where(SalaryAllowanceRow.allowance_id == allowance_id))
        return (res.rowcount or 0) > 0

    async def list_allowances(
        self,
        db: AsyncSession,
        employee_id: Optional[int] = None,
        active_on: Optional[date] = None,
    ) -> List[SalaryAllowanceRow]:
        stmt = select(SalaryAllowanceRow)
        if employee_id is not None:
            stmt = stmt.where(SalaryAllowanceRow.employee_id == employee_id)
        if active_on is not None:
            stmt = stmt.where(
                SalaryAllowanceRow.effective_from <= active_on,
                (SalaryAllowanceRow.effective_to.is_(None)) | (SalaryAllowanceRow.effective_to >= active_on),
            )
        stmt = stmt.order_by(SalaryAllowanceRow.employee_id.asc(), SalaryAllowanceRow.effective_from.desc())
        res = await db.execute(stmt)
        return list(res.scalars().all())

    # --------- Deductions ----------
    async def create_deduction(self, db: AsyncSession, payload: SalaryDeductionCreate) -> SalaryDeductionRow:
        obj = SalaryDeductionRow(**payload.model_dump())
        db.add(obj)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def update_deduction(self, db: AsyncSession, deduction_id: int, payload: SalaryDeductionUpdate) -> Optional[SalaryDeductionRow]:
        obj = await db.get(SalaryDeductionRow, deduction_id)
        if not obj:
            return None
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.flush()
        await db.refresh(obj)
        return obj

    async def delete_deduction(self, db: AsyncSession, deduction_id: int) -> bool:
        res = await db.execute(delete(SalaryDeductionRow).where(SalaryDeductionRow.deduction_id == deduction_id))
        return (res.rowcount or 0) > 0

    async def list_deductions(
        self,
        db: AsyncSession,
        employee_id: Optional[int] = None,
        active_on: Optional[date] = None,
    ) -> List[SalaryDeductionRow]:
        stmt = select(SalaryDeductionRow)
        if employee_id is not None:
            stmt = stmt.where(SalaryDeductionRow.employee_id == employee_id)
        if active_on is not None:
            stmt = stmt.where(
                SalaryDeductionRow.effective_from <= active_on,
                (SalaryDeductionRow.effective_to.is_(None)) | (SalaryDeductionRow.effective_to >= active_on),
            )
        stmt = stmt.order_by(SalaryDeductionRow.employee_id.asc(), SalaryDeductionRow.effective_from.desc())
        res = await db.execute(stmt)
        return list(res.scalars().all())

    # --------- Effective composition ----------
    async def effective_comp(
        self,
        db: AsyncSession,
        employee_id: int,
        on_date: date,
    ) -> Tuple[Optional[SalaryRow], List[SalaryAllowanceRow], List[SalaryDeductionRow], Dict[str, Decimal]]:
        base = await self.get_latest_salary(db, employee_id)
        allows = await self.list_allowances(db, employee_id=employee_id, active_on=on_date)
        deducts = await self.list_deductions(db, employee_id=employee_id, active_on=on_date)

        totals: Dict[str, Decimal] = {}
        if base:
            totals["USD"] = totals.get("USD", Decimal("0.00")) + Decimal(str(base.amount))
        for a in allows:
            cur = (a.currency or "USD").strip()
            totals[cur] = totals.get(cur, Decimal("0.00")) + Decimal(str(a.amount))
        for d in deducts:
            cur = (d.currency or "USD").strip()
            totals[cur] = totals.get(cur, Decimal("0.00")) - Decimal(str(d.amount))

        return base, allows, deducts, totals


def get_salary_service() -> SalaryService:
    return SalaryService()
