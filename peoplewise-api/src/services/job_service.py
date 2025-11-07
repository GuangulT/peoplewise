from __future__ import annotations
from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from src.models.job import Job
from src.models.performance import PayGrade
from src.schemas.job_title import JobCreate, JobUpdate, JobRead
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams
from src.core.sorting import SortingParams
from src.core.exceptions import ValidationError

class JobService:
    async def create_job(self, db: AsyncSession, data: JobCreate) -> JobRead:
        pg = await db.scalar(select(PayGrade).where(PayGrade.pay_grade_id == data.pay_grade_id))
        if not pg:
            raise ValidationError(f"Pay grade {data.pay_grade_id} not found")
        obj = Job(**data.model_dump())
        db.add(obj)
        try:
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to create job: {e}")
        await db.refresh(obj)
        return JobRead.model_validate(obj)

    async def get_job(self, db: AsyncSession, job_id: int) -> Optional[JobRead]:
        obj = await db.scalar(select(Job).where(Job.job_id == job_id))
        return JobRead.model_validate(obj) if obj else None

    async def list_jobs(
        self,
        db: AsyncSession,
        pagination: PaginationParams,
        sorting: SortingParams,
        pay_grade_id: Optional[int] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[JobRead], PaginationInfo]:
        q = select(Job)
        if pay_grade_id is not None:
            q = q.where(Job.pay_grade_id == pay_grade_id)
        if search:
            like = f"%{search}%"
            q = q.where(Job.job_title.ilike(like) | Job.job_description.ilike(like))

        total_items = await db.scalar(select(func.count()).select_from(q.subquery()))
        order_by_cols = sorting.get_sqlalchemy_order_by(Job) or [Job.job_title.asc()]
        q = q.order_by(*order_by_cols).offset(pagination.offset).limit(pagination.limit)

        rows = (await db.scalars(q)).all()
        items = [JobRead.model_validate(r) for r in rows]

        total_pages = (total_items + pagination.limit - 1) // pagination.limit or 1
        page_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )
        return items, page_info

    async def update_job(self, db: AsyncSession, job_id: int, data: JobUpdate) -> Optional[JobRead]:
        obj = await db.scalar(select(Job).where(Job.job_id == job_id))
        if not obj:
            return None
        upd = data.model_dump(exclude_unset=True)
        if "pay_grade_id" in upd and upd["pay_grade_id"] is not None:
            pg = await db.scalar(select(PayGrade).where(PayGrade.pay_grade_id == upd["pay_grade_id"]))
            if not pg:
                raise ValidationError(f"Pay grade {upd['pay_grade_id']} not found")
        for k, v in upd.items():
            setattr(obj, k, v)
        try:
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to update job: {e}")
        await db.refresh(obj)
        return JobRead.model_validate(obj)

    async def delete_job(self, db: AsyncSession, job_id: int) -> bool:
        obj = await db.scalar(select(Job).where(Job.job_id == job_id))
        if not obj:
            return False
        # Optional: block delete if referenced by employees
        in_use = await db.scalar(
            select(func.count()).select_from(Job).join(Job.employees).where(Job.job_id == job_id)
        )
        if in_use and in_use > 0:
            raise ValidationError("Cannot delete job: employees currently assigned to this job")
        await db.delete(obj)
        try:
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to delete job: {e}")
        return True

def get_job_service() -> JobService:
    return JobService()
