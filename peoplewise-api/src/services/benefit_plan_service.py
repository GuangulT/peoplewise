from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.benefit_plan import BenefitPlan
from src.schemas.benefit_plan import BenefitPlanCreate, BenefitPlanUpdate

# ---------- CRUD Service Layer ----------

async def get_benefit_plan(db: AsyncSession, plan_id: int) -> BenefitPlan:
    """Fetch one benefit plan or raise 404"""
    result = await db.execute(select(BenefitPlan).where(BenefitPlan.plan_id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Benefit plan not found")
    return plan


async def list_benefit_plans(
    db: AsyncSession,
    q: Optional[str] = None,
    category: Optional[str] = None,
    offset: int = 0,
    limit: int = 50
):
    """List benefit plans with optional filtering and pagination"""
    stmt = select(BenefitPlan)
    count_stmt = select(func.count(BenefitPlan.plan_id))

    if q:
        ilike = f"%{q}%"
        stmt = stmt.where(BenefitPlan.plan_name.ilike(ilike))
        count_stmt = count_stmt.where(BenefitPlan.plan_name.ilike(ilike))

    if category:
        stmt = stmt.where(BenefitPlan.category == category)
        count_stmt = count_stmt.where(BenefitPlan.category == category)

    total = (await db.execute(count_stmt)).scalar_one()
    result = await db.execute(
        stmt.order_by(BenefitPlan.plan_name).offset(offset).limit(limit)
    )
    return total, result.scalars().all()


async def create_benefit_plan(db: AsyncSession, data: BenefitPlanCreate) -> BenefitPlan:
    """Create a new benefit plan"""
    plan = BenefitPlan(plan_name=data.plan_name.strip(), category=data.category.strip())
    db.add(plan)
    try:
        await db.commit()
        await db.refresh(plan)
        return plan
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plan name already exists")


async def update_benefit_plan(
    db: AsyncSession, plan_id: int, data: BenefitPlanUpdate
) -> BenefitPlan:
    """Update an existing plan"""
    plan = await get_benefit_plan(db, plan_id)

    if data.plan_name is not None:
        plan.plan_name = data.plan_name.strip()
    if data.category is not None:
        plan.category = data.category.strip()

    try:
        await db.commit()
        await db.refresh(plan)
        return plan
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plan name already exists")


async def delete_benefit_plan(db: AsyncSession, plan_id: int):
    """Delete a benefit plan"""
    plan = await get_benefit_plan(db, plan_id)
    await db.delete(plan)
    await db.commit()
