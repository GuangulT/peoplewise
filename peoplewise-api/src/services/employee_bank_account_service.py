from __future__ import annotations
from typing import List, Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.employee_experience import EmployeeBankAccount
from src.schemas.employee_experience import (
    BankAccountCreate, BankAccountUpdate, BankAccountRead
)


class EmployeeBankAccountService:

    def _row_to_dict(self, r: EmployeeBankAccount) -> dict:
        """Map ORM EmployeeBankAccount -> dict matching BankAccountRead fields.

        This normalizes attribute names (e.g. account_last4 -> account_number_last4)
        and ensures optional fields are present for Pydantic validation.
        """
        return {
            "bank_account_id": getattr(r, "bank_account_id", None),
            "employee_id": getattr(r, "employee_id", None),
            "account_type": getattr(r, "account_type", None),
            "bank_name": getattr(r, "bank_name", None),
            # country stored as alpha-2 in model; truncate/normalize defensively
            "country": (getattr(r, "country", None)[:2] if getattr(r, "country", None) else None),
            "currency": getattr(r, "currency", None),
            "account_number_last4": getattr(r, "account_last4", None),
            "routing_number": getattr(r, "routing_number", None),
            "iban": getattr(r, "iban", None),
            "swift_bic": getattr(r, "swift_bic", None),
            "is_primary": getattr(r, "is_primary", False),
            "active": getattr(r, "active", True),
            "valid_from": getattr(r, "valid_from", None),
            "valid_to": getattr(r, "valid_to", None),
            "created_at": getattr(r, "created_at", None),
            "updated_at": getattr(r, "updated_at", None),
        }

    async def list_by_employee(self, db: AsyncSession, employee_id: int) -> List[BankAccountRead]:
        stmt = select(EmployeeBankAccount).where(EmployeeBankAccount.employee_id == employee_id).order_by(
            EmployeeBankAccount.is_primary.desc(), EmployeeBankAccount.created_at.asc()
        )
        rows = (await db.execute(stmt)).scalars().all()
        result: List[BankAccountRead] = []
        for r in rows:
            try:
                d = self._row_to_dict(r)
                result.append(BankAccountRead.model_validate(d))
            except Exception:
                # defensive: skip malformed rows rather than raising 500
                # TODO: add logging here if desired
                continue
        return result

    async def get(self, db: AsyncSession, employee_id: int, bank_account_id: int) -> Optional[BankAccountRead]:
        stmt = select(EmployeeBankAccount).where(
            EmployeeBankAccount.employee_id == employee_id,
            EmployeeBankAccount.bank_account_id == bank_account_id
        )
        row = (await db.execute(stmt)).scalar_one_or_none()
        if not row:
            return None
        return BankAccountRead.model_validate(self._row_to_dict(row))

    async def create(self, db: AsyncSession, employee_id: int, payload: BankAccountCreate) -> BankAccountRead:
        obj = EmployeeBankAccount(employee_id=employee_id, **payload.model_dump())
        if obj.is_primary:
            await db.execute(
                update(EmployeeBankAccount)
                .where(EmployeeBankAccount.employee_id == employee_id, EmployeeBankAccount.is_primary == True)  # noqa: E712
                .values(is_primary=False)
            )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return BankAccountRead.model_validate(self._row_to_dict(obj))

    async def update(self, db: AsyncSession, employee_id: int, bank_account_id: int, payload: BankAccountUpdate) -> Optional[BankAccountRead]:
        obj_stmt = select(EmployeeBankAccount).where(
            EmployeeBankAccount.employee_id == employee_id,
            EmployeeBankAccount.bank_account_id == bank_account_id
        )
        obj = (await db.execute(obj_stmt)).scalar_one_or_none()
        if not obj:
            return None

        incoming = payload.model_dump(exclude_unset=True)
        make_primary = incoming.pop("is_primary", None)

        for k, v in incoming.items():
            setattr(obj, k, v)

        if make_primary is True:
            await db.execute(
                update(EmployeeBankAccount)
                .where(EmployeeBankAccount.employee_id == employee_id, EmployeeBankAccount.is_primary == True)  # noqa: E712
                .values(is_primary=False)
            )
            obj.is_primary = True
        await db.commit()
        await db.refresh(obj)
        return BankAccountRead.model_validate(self._row_to_dict(obj))

    async def delete(self, db: AsyncSession, employee_id: int, bank_account_id: int) -> bool:
        res = await db.execute(
            delete(EmployeeBankAccount).where(
                EmployeeBankAccount.employee_id == employee_id,
                EmployeeBankAccount.bank_account_id == bank_account_id
            )
        )
        await db.commit()
        return res.rowcount > 0

    async def set_primary(self, db: AsyncSession, employee_id: int, bank_account_id: int) -> Optional[BankAccountRead]:
        obj_stmt = select(EmployeeBankAccount).where(
            EmployeeBankAccount.employee_id == employee_id,
            EmployeeBankAccount.bank_account_id == bank_account_id
        )
        obj = (await db.execute(obj_stmt)).scalar_one_or_none()
        if not obj:
            return None

        await db.execute(
            update(EmployeeBankAccount)
            .where(EmployeeBankAccount.employee_id == employee_id, EmployeeBankAccount.is_primary == True)  # noqa: E712
            .values(is_primary=False)
        )
        obj.is_primary = True
        await db.commit()
        await db.refresh(obj)
        return BankAccountRead.model_validate(self._row_to_dict(obj))


def get_employee_bank_account_service() -> EmployeeBankAccountService:
    return EmployeeBankAccountService()
