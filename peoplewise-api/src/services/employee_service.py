import logging
from datetime import datetime, timezone
from typing import List, Optional, Tuple

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from src.models.job import Job 
from src.core.filtering import ModelFilterSet
from src.core.pagination import PaginationParams
from src.core.sorting import SortingParams
from src.models.department import Department
from src.schemas.job_title import JobBase, JobCreate, JobUpdate, JobRead, JobReadMinimal
from src.schemas.job_position import (
    JobPositionBase, JobPositionCreate, JobPositionUpdate,
    JobPositionResponse, JobPositionMinimal
)

from src.models.employee import Employee
from src.schemas.common import PaginationInfo
from src.schemas.employee import EmployeeCreate, EmployeeUpdate

logger = logging.getLogger(__name__)


class EmployeeService:
    # ---------- helpers ----------

    async def _validate_foreign_keys(
        self,
        db: AsyncSession,
        department_id: int,
        job_id: int,
        manager_id: Optional[int] = None,
    ) -> None:
        # Department
        dep = (await db.execute(select(Department).where(Department.department_id == department_id))).scalar_one_or_none()
        if not dep:
            raise ValueError(f"Department with ID {department_id} does not exist")

        # Job
        job = (await db.execute(select(Job).where(Job.job_id == job_id))).scalar_one_or_none()
        if not job:
            raise ValueError(f"Job with ID {job_id} does not exist")

        # Manager (optional)
        if manager_id is not None:
            mgr = (await db.execute(select(Employee).where(Employee.employee_id == manager_id))).scalar_one_or_none()
            if not mgr:
                raise ValueError(f"Manager with ID {manager_id} does not exist")

    # ---------- CRUD ----------

    async def create_employee(self, db: AsyncSession, employee_data: EmployeeCreate) -> Optional[Employee]:
        try:
            await self._validate_foreign_keys(
                db,
                department_id=employee_data.department_id,
                job_id=employee_data.job_id,
                manager_id=employee_data.manager_id,
            )

            db_emp = Employee(**employee_data.model_dump(exclude_unset=True))
            db.add(db_emp)
            await db.commit()
            await db.refresh(db_emp)

            # Load relationships for response
            result = await db.execute(
                select(Employee)
                .where(Employee.employee_id == db_emp.employee_id)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                )
            )
            return result.scalar_one()

        except IntegrityError as e:
            await db.rollback()
            msg = str(e.orig).lower()
            if "duplicate" in msg or "unique" in msg:
                if "ssn" in msg:
                    raise ValueError("An employee with this SSN already exists")
                if "email" in msg:
                    raise ValueError("An employee with this email already exists")
                raise ValueError("Duplicate data found for employee")
            if "foreign key" in msg:
                raise ValueError("Invalid reference department/job/manager not found")
            logger.exception("Integrity error creating employee")
            raise ValueError("Database constraint violation occurred")

        except SQLAlchemyError:
            await db.rollback()
            logger.exception("DB error creating employee")
            raise ValueError("Database error occurred while creating employee")

        except Exception:
            await db.rollback()
            logger.exception("Unexpected error creating employee")
            raise ValueError("An unexpected error occurred while creating employee")

    async def get_employee_by_id(self, db: AsyncSession, employee_id: int) -> Optional[Employee]:
        try:
            result = await db.execute(
                select(Employee)
                .where(Employee.employee_id == employee_id)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                )
            )
            return result.scalar_one_or_none()
        except Exception:
            logger.exception("Error reading employee %s", employee_id)
            return None

    async def list_employees(
        self,
        db: AsyncSession,
        pagination: PaginationParams,
        sorting: SortingParams,
        filters: ModelFilterSet,
    ) -> Tuple[List[Employee], PaginationInfo]:
        try:
            query = (
                select(Employee)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                )
            )

            # filters (dynamic)
            conditions = filters.get_sqlalchemy_filter_conditions()
            if conditions:
                query = query.where(*conditions)

            # total count
            total_items = (
                await db.execute(select(func.count()).select_from(query.subquery()))
            ).scalar_one()

            # sorting
            order_by_clauses = sorting.get_sqlalchemy_order_by(Employee)
            if order_by_clauses:
                query = query.order_by(*order_by_clauses)

            # pagination
            query = query.offset(pagination.offset).limit(pagination.limit)

            items = list((await db.execute(query)).scalars().all())
            page_info = create_pagination_info(total_items, pagination)
            return items, page_info

        except Exception:
            logger.exception("Error listing employees")
            return [], PaginationInfo(
                page=pagination.page,
                limit=pagination.limit,
                total_items=0,
                total_pages=1,
                has_next=False,
                has_prev=False,
            )

    async def update_employee(self, db: AsyncSession, employee_id: int, payload: EmployeeUpdate) -> Optional[Employee]:
        try:
            emp = await self.get_employee_by_id(db, employee_id)
            if not emp:
                raise ValueError(f"Employee with ID {employee_id} does not exist")

            data = payload.model_dump(exclude_unset=True)

            # validate FKs if present
            if any(k in data for k in ("department_id", "job_id", "manager_id")):
                await self._validate_foreign_keys(
                    db,
                    department_id=data.get("department_id", emp.department_id),
                    job_id=data.get("job_id", emp.job_id),
                    manager_id=data.get("manager_id", emp.manager_id),
                )

            for k, v in data.items():
                setattr(emp, k, v)

            if hasattr(emp, "updated_at"):
                emp.updated_at = datetime.now(timezone.utc)

            await db.commit()
            await db.refresh(emp)

            # reload relationships
            result = await db.execute(
                select(Employee)
                .where(Employee.employee_id == emp.employee_id)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                )
            )
            return result.scalar_one()

        except IntegrityError as e:
            await db.rollback()
            msg = str(e.orig).lower()
            if "duplicate" in msg or "unique" in msg:
                if "ssn" in msg:
                    raise ValueError("An employee with this SSN already exists")
                if "email" in msg:
                    raise ValueError("An employee with this email already exists")
                raise ValueError("Duplicate data found for employee")
            if "foreign key" in msg:
                raise ValueError("Invalid reference department/job/manager not found")
            logger.exception("Integrity error updating employee")
            raise ValueError("Database constraint violation occurred")

        except SQLAlchemyError:
            await db.rollback()
            logger.exception("DB error updating employee")
            raise ValueError("Database error occurred while updating employee")

        except Exception:
            await db.rollback()
            logger.exception("Unexpected error updating employee")
            raise ValueError("An unexpected error occurred while updating employee")

    async def delete_employee(self, db: AsyncSession, employee_id: int) -> bool:
        """
        Current DB has no `is_active` or `terminated_at`.
        We perform a hard delete (you can add soft-delete later).
        """
        try:
            emp = await self.get_employee_by_id(db, employee_id)
            if not emp:
                return False
            await db.delete(emp)
            await db.commit()
            return True
        except Exception:
            await db.rollback()
            logger.exception("Error deleting employee %s", employee_id)
            return False

    # ---------- Extras ----------

    async def get_employee_hierarchy(self, db: AsyncSession, employee_id: int) -> Optional[Employee]:
        try:
            result = await db.execute(
                select(Employee)
                .where(Employee.employee_id == employee_id)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                    selectinload(Employee.reports).selectinload(Employee.department),
                    selectinload(Employee.reports).selectinload(Employee.job),
                )
            )
            return result.scalar_one_or_none()
        except Exception:
            logger.exception("Error loading hierarchy for %s", employee_id)
            return None

    async def get_direct_reports(self, db: AsyncSession, manager_id: int) -> List[Employee]:
        try:
            result = await db.execute(
                select(Employee)
                .where(Employee.manager_id == manager_id)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                )
            )
            return list(result.scalars().all())
        except Exception:
            logger.exception("Error loading reports for manager %s", manager_id)
            return []

    async def search_employees(
        self,
        db: AsyncSession,
        search_term: str,
        pagination: PaginationParams,
    ) -> Tuple[List[Employee], PaginationInfo]:
        try:
            filt = or_(
                Employee.first_name.ilike(f"%{search_term}%"),
                Employee.last_name.ilike(f"%{search_term}%"),
                Employee.email.ilike(f"%{search_term}%"),
                Department.dept_name.ilike(f"%{search_term}%"),
                Job.job_title.ilike(f"%{search_term}%"),
            )

            query = (
                select(Employee)
                .outerjoin(Department, Department.department_id == Employee.department_id)
                .outerjoin(Job, Job.job_id == Employee.job_id)
                .where(filt)
                .options(
                    selectinload(Employee.department),
                    selectinload(Employee.job),
                    selectinload(Employee.manager),
                )
            )

            # count distinct employees
            total_items = (
                await db.execute(
                    select(func.count(Employee.employee_id.distinct()))
                    .select_from(
                        Employee.__table__
                        .outerjoin(Department.__table__, Department.department_id == Employee.department_id)
                        .outerjoin(Job.__table__, Job.job_id == Employee.job_id)
                    )
                    .where(filt)
                )
            ).scalar_one()

            query = query.offset(pagination.offset).limit(pagination.limit)
            items = list((await db.execute(query)).scalars().all())

            return items, create_pagination_info(total_items, pagination)

        except Exception:
            logger.exception("Error searching employees")
            return [], PaginationInfo(
                page=pagination.page,
                limit=pagination.limit,
                total_items=0,
                total_pages=1,
                has_next=False,
                has_prev=False,
            )


def create_pagination_info(total_items: int, pagination: PaginationParams) -> PaginationInfo:
    total_pages = (total_items + pagination.limit - 1) // pagination.limit or 1
    return PaginationInfo(
        page=pagination.page,
        limit=pagination.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=pagination.page < total_pages,
        has_prev=pagination.page > 1 and total_pages > 0,
    )


def get_employee_service() -> EmployeeService:
    return EmployeeService()
