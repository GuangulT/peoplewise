from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from src.models.certification import Certification
from src.schemas.certification import CertificationCreate, CertificationUpdate, CertificationRead
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams

class CertificationService:
    async def create(self, db: AsyncSession, data: CertificationCreate) -> CertificationRead:
        obj = Certification(**data.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return CertificationRead.model_validate(obj)

    async def get(self, db: AsyncSession, cert_id: int) -> CertificationRead | None:
        res = await db.execute(select(Certification).where(Certification.cert_id == cert_id))
        obj = res.scalar_one_or_none()
        return CertificationRead.model_validate(obj) if obj else None

    async def list(self, db: AsyncSession, pagination: PaginationParams, employee_id: Optional[int] = None) -> Tuple[List[CertificationRead], PaginationInfo]:
        stmt = select(Certification)
        if employee_id:
            stmt = stmt.where(Certification.employee_id == employee_id)
        stmt = stmt.order_by(desc(Certification.created_at)).offset(pagination.offset).limit(pagination.limit)
        res = await db.execute(stmt)
        items = [CertificationRead.model_validate(x) for x in res.scalars().all()]
        total = len(items)
        page_info = PaginationInfo(
            page=pagination.page, limit=pagination.limit,
            total_items=total, total_pages=max(1, (total + pagination.limit - 1)//pagination.limit),
            has_next=pagination.page * pagination.limit < total, has_prev=pagination.page > 1
        )
        return items, page_info

    async def update(self, db: AsyncSession, cert_id: int, data: CertificationUpdate) -> CertificationRead | None:
        res = await db.execute(select(Certification).where(Certification.cert_id == cert_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return CertificationRead.model_validate(obj)

    async def delete(self, db: AsyncSession, cert_id: int) -> bool:
        res = await db.execute(select(Certification).where(Certification.cert_id == cert_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

def get_certification_service() -> CertificationService:
    return CertificationService()
