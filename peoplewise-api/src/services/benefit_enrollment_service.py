from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.benefit_plan import BenefitPlan
from src.models.benefit_enrollment import BenefitEnrollment


async def list_enrollments_by_employee(db: AsyncSession, employee_id: int) -> List[dict]:
    """Return enrollments for an employee joined with plan metadata."""
    stmt = (
        select(
            BenefitEnrollment.employee_id,
            BenefitEnrollment.plan_id,
            BenefitEnrollment.start_date,
            BenefitEnrollment.end_date,
            BenefitPlan.plan_name,
            BenefitPlan.category,
        )
        .join(BenefitPlan, BenefitPlan.plan_id == BenefitEnrollment.plan_id)
        .where(BenefitEnrollment.employee_id == employee_id)
        .order_by(BenefitEnrollment.start_date.desc())
    )

    res = await db.execute(stmt)
    rows = res.fetchall()
    items = []
    for r in rows:
        # r is a Row with named columns
        items.append({
            "employee_id": r.employee_id,
            "plan_id": r.plan_id,
            "plan_name": r.plan_name,
            "category": r.category,
            "start_date": r.start_date,
            "end_date": r.end_date,
        })
    return items
