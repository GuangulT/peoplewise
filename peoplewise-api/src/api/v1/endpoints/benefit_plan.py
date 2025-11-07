from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.db.database import get_db
from src.schemas.benefit_plan import (
    BenefitPlanCreate, BenefitPlanUpdate, BenefitPlanRead, BenefitPlanList
)
from src.services import benefit_plan_service as service
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser

router = APIRouter(
    prefix="/api/v1/benefits/plans",
    tags=["Benefits: Plans"]
)

@router.get("", response_model=BenefitPlanList)
async def list_plans(
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    q: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):
    total, items = await service.list_benefit_plans(db, q, category, offset, limit)
    return {"total": total, "items": items}


@router.get("/{plan_id}", response_model=BenefitPlanRead)
async def get_plan(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    return await service.get_benefit_plan(db, plan_id)


@router.post("", response_model=BenefitPlanRead, status_code=status.HTTP_201_CREATED)
async def create_plan(
    data: BenefitPlanCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    return await service.create_benefit_plan(db, data)


@router.patch("/{plan_id}", response_model=BenefitPlanRead)
async def update_plan(
    plan_id: int,
    data: BenefitPlanUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    return await service.update_benefit_plan(db, plan_id, data)


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plan(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    await service.delete_benefit_plan(db, plan_id)
    return None
