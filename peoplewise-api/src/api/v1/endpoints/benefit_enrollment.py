from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.benefit_enrollment import BenefitEnrollmentRead
from src.services import benefit_enrollment_service as service

router = APIRouter(
    prefix="/api/v1/benefits/enrollments",
    tags=["Benefits: Enrollments"],
)


@router.get("/{employee_id}", response_model=List[BenefitEnrollmentRead])
async def get_enrollments_for_employee(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    items = await service.list_enrollments_by_employee(db, employee_id)
    return items
