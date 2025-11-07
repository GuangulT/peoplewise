from __future__ import annotations
from typing import List, Tuple, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.models.job import Job
from src.models.employee import Employee
from src.models.department import Department
from src.models.performance import PayGrade
from src.schemas.job_position import JobPositionResponse
from src.schemas.job_title import JobReadMinimal
from src.schemas.department import DepartmentReadMinimal
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams

class JobPositionService:
    async def list_positions(
        self,
        db: AsyncSession,
        pagination: PaginationParams,
        department_id: Optional[int] = None,
        job_id: Optional[int] = None,
    ) -> Tuple[List[JobPositionResponse], PaginationInfo]:
        q = (
    select(
        Department.department_id,
        Department.dept_name,
        Job.job_id,
        Job.job_title,
        PayGrade.grade_name.label("pay_grade_name"),
        func.count(Employee.employee_id).label("headcount"),
    )
    .join(Employee, Employee.job_id == Job.job_id)
    .join(Department, Department.department_id == Employee.department_id)
    .join(PayGrade, PayGrade.pay_grade_id == Job.pay_grade_id)
    .group_by(
        Department.department_id, Department.dept_name,
        Job.job_id, Job.job_title,
        PayGrade.grade_name,
    )
)
        if department_id is not None:
            q = q.where(Department.department_id == department_id)
        if job_id is not None:
            q = q.where(Job.job_id == job_id)

        total_items = await db.scalar(select(func.count()).select_from(q.subquery()))
        q = q.order_by(Department.dept_name.asc(), Job.job_title.asc())
        q = q.offset(pagination.offset).limit(pagination.limit)
        rows = (await db.execute(q)).all()

        items: List[JobPositionResponse] = []
        for dept_id, dept_name, j_id, j_title, pg_name, headcount in rows:
            items.append(
                JobPositionResponse(
                    job=JobReadMinimal(job_id=j_id, job_title=j_title),
                    department=DepartmentReadMinimal(department_id=dept_id, dept_name=dept_name),
                    pay_grade_name=pg_name,
                    headcount=int(headcount or 0),
                )
            )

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

def get_job_position_service() -> JobPositionService:
    return JobPositionService()
