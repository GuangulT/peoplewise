from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from datetime import datetime, timezone

from src.models.asset import Asset, AssetAssignment
from src.schemas.asset import (
    AssetCreate, AssetUpdate, AssetRead,
    AssetAssignmentCreate, AssetAssignmentUpdate, AssetAssignmentRead
)
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams

class AssetService:
    async def create_asset(self, db: AsyncSession, data: AssetCreate) -> AssetRead:
        obj = Asset(**data.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return AssetRead.model_validate(obj)

    async def get_asset(self, db: AsyncSession, asset_id: int) -> AssetRead | None:
        res = await db.execute(select(Asset).where(Asset.asset_id == asset_id))
        obj = res.scalar_one_or_none()
        return AssetRead.model_validate(obj) if obj else None

    async def list_assets(self, db: AsyncSession, pagination: PaginationParams, q: Optional[str] = None) -> Tuple[List[AssetRead], PaginationInfo]:
        stmt = select(Asset)
        if q:
            # simple filter on tag/type/model
            from sqlalchemy import or_
            stmt = stmt.where(or_(Asset.tag.ilike(f"%{q}%"), Asset.type.ilike(f"%{q}%"), Asset.model.ilike(f"%{q}%")))
        stmt = stmt.order_by(desc(Asset.created_at)).offset(pagination.offset).limit(pagination.limit)
        res = await db.execute(stmt)
        items = [AssetRead.model_validate(x) for x in res.scalars().all()]
        total = len(items)
        page_info = PaginationInfo(
            page=pagination.page, limit=pagination.limit,
            total_items=total, total_pages=max(1, (total + pagination.limit - 1)//pagination.limit),
            has_next=pagination.page * pagination.limit < total, has_prev=pagination.page > 1
        )
        return items, page_info

    async def update_asset(self, db: AsyncSession, asset_id: int, data: AssetUpdate) -> AssetRead | None:
        res = await db.execute(select(Asset).where(Asset.asset_id == asset_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return None
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return AssetRead.model_validate(obj)

    async def delete_asset(self, db: AsyncSession, asset_id: int) -> bool:
        res = await db.execute(select(Asset).where(Asset.asset_id == asset_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

    # ---- Assignments ----
    async def assign_asset(self, db: AsyncSession, data: AssetAssignmentCreate) -> AssetAssignmentRead:
        # Optional: verify asset exists and is not assigned
        obj = AssetAssignment(**data.model_dump())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return AssetAssignmentRead.model_validate(obj)

    async def return_asset(self, db: AsyncSession, assignment_id: int) -> AssetAssignmentRead | None:
        res = await db.execute(select(AssetAssignment).where(AssetAssignment.assignment_id == assignment_id))
        obj = res.scalar_one_or_none()
        if not obj:
            return None
        if not obj.returned_at:
            obj.returned_at = datetime.now(timezone.utc)
        await db.commit()
        await db.refresh(obj)
        return AssetAssignmentRead.model_validate(obj)

    async def list_assignments(self, db: AsyncSession, asset_id: Optional[int], employee_id: Optional[int], pagination: PaginationParams) -> Tuple[List[AssetAssignmentRead], PaginationInfo]:
        stmt = select(AssetAssignment)
        if asset_id:
            stmt = stmt.where(AssetAssignment.asset_id == asset_id)
        if employee_id:
            stmt = stmt.where(AssetAssignment.employee_id == employee_id)
        stmt = stmt.order_by(desc(AssetAssignment.created_at)).offset(pagination.offset).limit(pagination.limit)
        res = await db.execute(stmt)
        items = [AssetAssignmentRead.model_validate(x) for x in res.scalars().all()]
        total = len(items)
        page_info = PaginationInfo(
            page=pagination.page, limit=pagination.limit,
            total_items=total, total_pages=max(1, (total + pagination.limit - 1)//pagination.limit),
            has_next=pagination.page * pagination.limit < total, has_prev=pagination.page > 1
        )
        return items, page_info

def get_asset_service() -> AssetService:
    return AssetService()
