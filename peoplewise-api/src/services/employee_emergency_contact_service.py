from __future__ import annotations
from typing import List, Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.employee_experience import EmployeeEmergencyContact
from src.schemas.employee_experience import (
    EmergencyContactCreate, EmergencyContactUpdate, EmergencyContactRead
)


class EmployeeEmergencyContactService:

    async def list_by_employee(self, db: AsyncSession, employee_id: int) -> List[EmergencyContactRead]:
        stmt = select(EmployeeEmergencyContact).where(EmployeeEmergencyContact.employee_id == employee_id).order_by(
            EmployeeEmergencyContact.is_primary.desc(), EmployeeEmergencyContact.created_at.asc()
        )
        rows = (await db.execute(stmt)).scalars().all()
        return [EmergencyContactRead.model_validate(r) for r in rows]

    async def get(self, db: AsyncSession, employee_id: int, contact_id: int) -> Optional[EmergencyContactRead]:
        stmt = select(EmployeeEmergencyContact).where(
            EmployeeEmergencyContact.employee_id == employee_id,
            EmployeeEmergencyContact.contact_id == contact_id
        )
        row = (await db.execute(stmt)).scalar_one_or_none()
        return EmergencyContactRead.model_validate(row) if row else None

    async def create(self, db: AsyncSession, employee_id: int, payload: EmergencyContactCreate) -> EmergencyContactRead:
        obj = EmployeeEmergencyContact(employee_id=employee_id, **payload.model_dump())
        if obj.is_primary:
            # demote existing primary
            await db.execute(
                update(EmployeeEmergencyContact)
                .where(EmployeeEmergencyContact.employee_id == employee_id, EmployeeEmergencyContact.is_primary == True)  # noqa: E712
                .values(is_primary=False)
            )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return EmergencyContactRead.model_validate(obj)

    async def update(self, db: AsyncSession, employee_id: int, contact_id: int, payload: EmergencyContactUpdate) -> Optional[EmergencyContactRead]:
        obj_stmt = select(EmployeeEmergencyContact).where(
            EmployeeEmergencyContact.employee_id == employee_id,
            EmployeeEmergencyContact.contact_id == contact_id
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
                update(EmployeeEmergencyContact)
                .where(EmployeeEmergencyContact.employee_id == employee_id, EmployeeEmergencyContact.is_primary == True)  # noqa: E712
                .values(is_primary=False)
            )
            obj.is_primary = True

        await db.commit()
        await db.refresh(obj)
        return EmergencyContactRead.model_validate(obj)

    async def delete(self, db: AsyncSession, employee_id: int, contact_id: int) -> bool:
        res = await db.execute(
            delete(EmployeeEmergencyContact).where(
                EmployeeEmergencyContact.employee_id == employee_id,
                EmployeeEmergencyContact.contact_id == contact_id
            )
        )
        await db.commit()
        return res.rowcount > 0

    async def set_primary(self, db: AsyncSession, employee_id: int, contact_id: int) -> Optional[EmergencyContactRead]:
        obj_stmt = select(EmployeeEmergencyContact).where(
            EmployeeEmergencyContact.employee_id == employee_id,
            EmployeeEmergencyContact.contact_id == contact_id
        )
        obj = (await db.execute(obj_stmt)).scalar_one_or_none()
        if not obj:
            return None

        await db.execute(
            update(EmployeeEmergencyContact)
            .where(EmployeeEmergencyContact.employee_id == employee_id, EmployeeEmergencyContact.is_primary == True)  # noqa: E712
            .values(is_primary=False)
        )
        obj.is_primary = True
        await db.commit()
        await db.refresh(obj)
        return EmergencyContactRead.model_validate(obj)


def get_employee_emergency_contact_service() -> EmployeeEmergencyContactService:
    return EmployeeEmergencyContactService()
