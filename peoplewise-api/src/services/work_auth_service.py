from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from src.models.work_auth import WorkAuthorization
from src.schemas.work_auth import WorkAuthCreate, WorkAuthUpdate, WorkAuthRead
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams

class WorkAuthService:
    async def create(self, db: AsyncSession, data: WorkAuthCreate) -> WorkAuthRead:
        obj = WorkAuthorization(**data.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return WorkAuthRead.model_validate(obj)

    async def get(self, db: AsyncSession, wa_id: int) -> WorkAuthRead | None:
        res = await db.execute(select(WorkAuthorization).where(WorkAuthorization.wa_id == wa_id))
        obj = res.scalar_one_or_none()
        return WorkAuthRead.model_validate(obj) if obj else None

    async def list(self, db: AsyncSession, pagination: PaginationParams, employee_id: Optional[int] = None) -> Tuple[List[WorkAuthRead], PaginationInfo]:
        stmt = select(WorkAuthorization)
        if employee_id:
            stmt = stmt.where(WorkAuthorization.employee_id == employee_id)
        stmt = stmt.order_by(desc(WorkAuthorization.created_at)).offset(pagination.offset).limit(pagination.limit)
        res = await db.execute(stmt)
        items = [WorkAuthRead.model_validate(x) for x in res.scalars().all()]
        total = len(items)
        page_info = PaginationInfo(
            page=pagination.page, limit=pagination.limit,
            total_items=total, total_pages=max(1, (total + pagination.limit - 1)//pagination.limit),
            has_next=pagination.page * pagination.limit < total, has_prev=pagination.page > 1
        )
        return items, page_info

    async def update(self, db: AsyncSession, wa_id: int, data: WorkAuthUpdate) -> WorkAuthRead | None:
        res = await db.execute(select(WorkAuthorization).where(WorkAuthorization.wa_id == wa_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return WorkAuthRead.model_validate(obj)

    async def delete(self, db: AsyncSession, wa_id: int) -> bool:
        res = await db.execute(select(WorkAuthorization).where(WorkAuthorization.wa_id == wa_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

def get_work_auth_service() -> WorkAuthService:
    return WorkAuthService()
