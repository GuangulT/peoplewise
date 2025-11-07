from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timezone

from src.models.hr_case import HRCase, HRCaseStatusEnum
from src.schemas.hr_case import HRCaseCreate, HRCaseUpdate, HRCaseRead
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams

class HRCaseService:
    async def create(self, db: AsyncSession, data: HRCaseCreate) -> HRCaseRead:
        obj = HRCase(**data.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return HRCaseRead.model_validate(obj)

    async def get(self, db: AsyncSession, case_id: int) -> HRCaseRead | None:
        res = await db.execute(select(HRCase).where(HRCase.case_id == case_id))
        obj = res.scalar_one_or_none()
        return HRCaseRead.model_validate(obj) if obj else None

    async def list(
        self, db: AsyncSession, pagination: PaginationParams,
        status: Optional[HRCaseStatusEnum] = None, employee_id: Optional[int] = None
    ) -> Tuple[List[HRCaseRead], PaginationInfo]:
        stmt = select(HRCase)
        if status:
            stmt = stmt.where(HRCase.status == status)
        if employee_id:
            stmt = stmt.where(HRCase.employee_id == employee_id)
        stmt = stmt.order_by(desc(HRCase.created_at)).offset(pagination.offset).limit(pagination.limit)
        res = await db.execute(stmt)
        items = [HRCaseRead.model_validate(x) for x in res.scalars().all()]
        total = len(items)  # quick path; for large sets add COUNT(*)
        page_info = PaginationInfo(
            page=pagination.page, limit=pagination.limit,
            total_items=total, total_pages=max(1, (total + pagination.limit - 1)//pagination.limit),
            has_next=pagination.page * pagination.limit < total, has_prev=pagination.page > 1
        )
        return items, page_info

    async def update(self, db: AsyncSession, case_id: int, data: HRCaseUpdate) -> HRCaseRead | None:
        res = await db.execute(select(HRCase).where(HRCase.case_id == case_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        if obj.status == HRCaseStatusEnum.closed and not obj.closed_at:
            obj.closed_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(obj)
        return HRCaseRead.model_validate(obj)

    async def delete(self, db: AsyncSession, case_id: int) -> bool:
        res = await db.execute(select(HRCase).where(HRCase.case_id == case_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

def get_hr_case_service() -> HRCaseService:
    return HRCaseService()
