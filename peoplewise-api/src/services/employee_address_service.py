from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.employee_address import EmployeeAddress
from src.schemas.employee_address import (
    EmployeeAddressCreate,
    EmployeeAddressRead,
    EmployeeAddressUpdate,
)


class EmployeeAddressService:
    def _row_to_dict(self, obj: EmployeeAddress) -> dict:
        # map SQLAlchemy object to a plain dict suitable for Pydantic validation
        # coerce or normalize fields that may violate schema constraints (e.g., country length)
        d = {
            "address_id": getattr(obj, "address_id", None),
            "employee_id": getattr(obj, "employee_id", None),
            "type": getattr(obj, "type", None),
            "line1": getattr(obj, "line1", None),
            "line2": getattr(obj, "line2", None),
            "city": getattr(obj, "city", None),
            "state": getattr(obj, "state", None),
            "postal_code": getattr(obj, "postal_code", None),
            # normalize country to at most 2 chars (API expects ISO-3166 alpha-2)
            "country": (getattr(obj, "country", None) or None)[:2] if getattr(obj, "country", None) else None,
            "is_primary": getattr(obj, "is_primary", False),
            "valid_from": getattr(obj, "valid_from", None),
            "valid_to": getattr(obj, "valid_to", None),
            "created_at": getattr(obj, "created_at", None),
            "updated_at": getattr(obj, "updated_at", None),
        }
        return d

    async def list_by_employee(self, db: AsyncSession, employee_id: int) -> List[EmployeeAddressRead]:
        q = select(EmployeeAddress).where(EmployeeAddress.employee_id == employee_id).order_by(
            EmployeeAddress.is_primary.desc(), EmployeeAddress.address_id.asc()
        )
        res = await db.execute(q)
        items = res.scalars().all()
        out: List[EmployeeAddressRead] = []
        for i in items:
            try:
                out.append(EmployeeAddressRead.model_validate(self._row_to_dict(i)))
            except Exception:
                # If validation fails for a single row, skip it but continue returning others
                # (avoids 500 when a single malformed row exists in DB)
                continue
        return out

    async def get(self, db: AsyncSession, employee_id: int, address_id: int) -> Optional[EmployeeAddressRead]:
        q = select(EmployeeAddress).where(
            EmployeeAddress.employee_id == employee_id,
            EmployeeAddress.address_id == address_id,
        )
        res = await db.execute(q)
        obj = res.scalars().first()
        if not obj:
            return None
        try:
            return EmployeeAddressRead.model_validate(self._row_to_dict(obj))
        except Exception:
            return None

    async def create(self, db: AsyncSession, employee_id: int, payload: EmployeeAddressCreate) -> EmployeeAddressRead:
        # If creating a new primary address, unset existing primaries
        if payload.is_primary:
            await db.execute(
                update(EmployeeAddress)
                .where(EmployeeAddress.employee_id == employee_id, EmployeeAddress.is_primary.is_(True))
                .values(is_primary=False)
            )

        obj = EmployeeAddress(
            employee_id=employee_id,
            **payload.model_dump(),
        )
        db.add(obj)
        await db.flush()   # get PK
        await db.refresh(obj)
        # validate/normalize via dict mapping
        return EmployeeAddressRead.model_validate(self._row_to_dict(obj))

    async def update(self, db: AsyncSession, employee_id: int, address_id: int, payload: EmployeeAddressUpdate) -> Optional[EmployeeAddressRead]:
        q = select(EmployeeAddress).where(
            EmployeeAddress.employee_id == employee_id,
            EmployeeAddress.address_id == address_id,
        )
        res = await db.execute(q)
        obj = res.scalars().first()
        if not obj:
            return None

        data = payload.model_dump(exclude_unset=True)

        # handle primary flip
        if "is_primary" in data and data["is_primary"] is True:
            await db.execute(
                update(EmployeeAddress)
                .where(EmployeeAddress.employee_id == employee_id, EmployeeAddress.is_primary.is_(True))
                .values(is_primary=False)
            )

        for k, v in data.items():
            setattr(obj, k, v)

        await db.flush()
        await db.refresh(obj)
        try:
            return EmployeeAddressRead.model_validate(self._row_to_dict(obj))
        except Exception:
            return None

    async def delete(self, db: AsyncSession, employee_id: int, address_id: int) -> bool:
        res = await db.execute(
            delete(EmployeeAddress).where(
                EmployeeAddress.employee_id == employee_id,
                EmployeeAddress.address_id == address_id,
            )
        )
        return res.rowcount > 0

    async def make_primary(self, db: AsyncSession, employee_id: int, address_id: int) -> Optional[EmployeeAddressRead]:
        # unset existing
        await db.execute(
            update(EmployeeAddress)
            .where(EmployeeAddress.employee_id == employee_id, EmployeeAddress.is_primary.is_(True))
            .values(is_primary=False)
        )
        # set chosen
        res = await db.execute(
            update(EmployeeAddress)
            .where(EmployeeAddress.employee_id == employee_id, EmployeeAddress.address_id == address_id)
            .values(is_primary=True)
            .returning(EmployeeAddress)
        )
        obj = res.scalars().first()
        if not obj:
            return None
        try:
            return EmployeeAddressRead.model_validate(self._row_to_dict(obj))
        except Exception:
            return None


def get_employee_address_service() -> EmployeeAddressService:
    return EmployeeAddressService()
