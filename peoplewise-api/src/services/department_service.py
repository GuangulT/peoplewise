from typing import List, Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func, and_
from sqlalchemy.exc import IntegrityError

from src.models.department import Department
from src.models.employee import Employee
from src.models.location import Location
from src.schemas.department import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentRead,
    DepartmentReadMinimal,
    LocationReadMinimal,
)
from src.schemas.employee import ManagerReadMinimal
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams
from src.core.sorting import SortingParams
from src.core.filtering import ModelFilterSet
from src.core.exceptions import ValidationError, NotFoundError


class DepartmentService:
    # ---------- internal helpers ----------

    async def _get_department_orm_by_id(
        self, db: AsyncSession, department_id: int
    ) -> Optional[Department]:
        stmt = (
            select(Department)
            .where(Department.department_id == department_id)
            .options(
                selectinload(Department.parent),
                selectinload(Department.children),
                selectinload(Department.location).selectinload(Location.country),
                selectinload(Department.employees).selectinload(Employee.manager),
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def _get_employee_count(self, db: AsyncSession, department_id: int) -> int:
        count_stmt = select(func.count(Employee.employee_id)).where(
            Employee.department_id == department_id
        )
        result = await db.execute(count_stmt)
        return int(result.scalar_one())

    async def _get_department_manager(
        self, db: AsyncSession, department_id: int
    ) -> Optional[Employee]:
        # Simplified "manager": an employee in this department with manager_id IS NULL
        stmt = (
            select(Employee)
            .where(
                and_(
                    Employee.department_id == department_id,
                    Employee.manager_id.is_(None),
                )
            )
            .options(
                selectinload(Employee.department),
                selectinload(Employee.job),
            )
            .limit(1)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def _populate_department_read(
        self, db: AsyncSession, dept: Department
    ) -> DepartmentRead:
        # Manager
        mgr = await self._get_department_manager(db, dept.department_id)
        manager_data = (
            ManagerReadMinimal(
                employee_id=mgr.employee_id,
                first_name=mgr.first_name,
                last_name=mgr.last_name,
                email=mgr.email,
            )
            if mgr
            else None
        )

        # Parent
        parent_data = None
        if dept.parent_dept_id:
            parent_stmt = select(Department).where(Department.department_id == dept.parent_dept_id)
            parent_res = await db.execute(parent_stmt)
            parent = parent_res.scalar_one_or_none()
            if parent:
                parent_data = DepartmentReadMinimal(
                    department_id=parent.department_id,
                    dept_name=parent.dept_name,
                )

        # Children
        children_stmt = select(Department).where(Department.parent_dept_id == dept.department_id)
        children_res = await db.execute(children_stmt)
        children = children_res.scalars().all()
        children_data = [
            DepartmentReadMinimal(department_id=c.department_id, dept_name=c.dept_name)
            for c in children
        ]

        # Location (+ country), fully eager to avoid async lazy loads
        location_data = None
        if dept.location_id:
            loc_stmt = (
                select(Location)
                .options(selectinload(Location.country))
                .where(Location.location_id == dept.location_id)
            )
            loc_res = await db.execute(loc_stmt)
            loc = loc_res.scalar_one_or_none()
            if loc:
                country_name = loc.country.country_name if getattr(loc, "country", None) else "Unknown"
                location_data = LocationReadMinimal(
                    location_id=loc.location_id,
                    city=loc.city,
                    country=country_name,
                )

        emp_count = await self._get_employee_count(db, dept.department_id)

        return DepartmentRead(
            department_id=dept.department_id,
            dept_name=dept.dept_name,
            parent_dept_id=dept.parent_dept_id,
            location_id=dept.location_id,
            manager=manager_data,
            parent=parent_data,
            children=children_data,
            location=location_data,
            employee_count=emp_count,
            # timestamps intentionally omitted (DB has no such columns)
        )

    # ---------- public API used by endpoints ----------

    async def create_department(
        self, db: AsyncSession, department_data: DepartmentCreate
    ) -> Optional[DepartmentRead]:
        try:
            # Validate parent if provided
            if department_data.parent_dept_id:
                parent = await self._get_department_orm_by_id(db, department_data.parent_dept_id)
                if not parent:
                    raise ValidationError(f"Parent department with ID {department_data.parent_dept_id} not found")

            # Validate location exists
            loc_stmt = select(Location).where(Location.location_id == department_data.location_id)
            loc_res = await db.execute(loc_stmt)
            if not loc_res.scalar_one_or_none():
                raise ValidationError(f"Location with ID {department_data.location_id} not found")

            db_dept = Department(**department_data.model_dump())
            db.add(db_dept)
            await db.commit()
            await db.refresh(db_dept)

            created = await self._get_department_orm_by_id(db, db_dept.department_id)
            if not created:
                raise ValidationError("Failed to retrieve created department")

            return await self._populate_department_read(db, created)
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to create department: {str(e)}")

    async def get_department_by_id(
        self, db: AsyncSession, department_id: int
    ) -> Optional[DepartmentRead]:
        db_dept = await self._get_department_orm_by_id(db, department_id)
        if not db_dept:
            return None
        return await self._populate_department_read(db, db_dept)

    async def list_departments(
        self,
        db: AsyncSession,
        pagination: PaginationParams,
        sorting: SortingParams,
        filters: ModelFilterSet,
        parent_id_filter: Optional[int] = None,
    ) -> Tuple[List[DepartmentRead], PaginationInfo]:
        query = (
            select(Department)
            .options(
                selectinload(Department.parent),
                selectinload(Department.children),
                selectinload(Department.location).selectinload(Location.country),
                selectinload(Department.employees),
            )
        )

        # apply filters
        filter_conditions = filters.get_sqlalchemy_filter_conditions()
        if filter_conditions:
            query = query.where(and_(*filter_conditions))

        # parent_id filter
        if parent_id_filter is not None:
            if parent_id_filter == 0:
                query = query.where(Department.parent_dept_id.is_(None))
            else:
                query = query.where(Department.parent_dept_id == parent_id_filter)

        # count
        total_items = int((await db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())

        # sorting (default by dept_name)
        order_by_clauses = sorting.get_sqlalchemy_order_by(Department)
        if order_by_clauses:
            query = query.order_by(*order_by_clauses)
        else:
            query = query.order_by(Department.dept_name)

        # pagination
        query = query.offset(pagination.offset).limit(pagination.limit)

        rows_res = await db.execute(query)
        rows = list(rows_res.scalars().all())

        items = [await self._populate_department_read(db, d) for d in rows]
        page_info = create_pagination_info(total_items, pagination)
        return items, page_info

    async def update_department(
        self, db: AsyncSession, department_id: int, department_data: DepartmentUpdate
    ) -> Optional[DepartmentRead]:
        db_dept = await self._get_department_orm_by_id(db, department_id)
        if not db_dept:
            return None

        try:
            # parent checks
            if department_data.parent_dept_id is not None:
                if department_data.parent_dept_id == department_id:
                    raise ValidationError("Department cannot be its own parent")

                if department_data.parent_dept_id != 0:
                    parent = await self._get_department_orm_by_id(db, department_data.parent_dept_id)
                    if not parent:
                        raise ValidationError(f"Parent department with ID {department_data.parent_dept_id} not found")

                    if await self._would_create_circular_reference(db, department_id, department_data.parent_dept_id):
                        raise ValidationError("Cannot set parent: would create circular reference")
                else:
                    # 0 means remove parent
                    department_data.parent_dept_id = None

            # location check
            if department_data.location_id is not None:
                loc_stmt = select(Location).where(Location.location_id == department_data.location_id)
                if not (await db.execute(loc_stmt)).scalar_one_or_none():
                    raise ValidationError(f"Location with ID {department_data.location_id} not found")

            # apply updates
            for k, v in department_data.model_dump(exclude_unset=True).items():
                setattr(db_dept, k, v)

            await db.commit()
            await db.refresh(db_dept)

            return await self._populate_department_read(db, db_dept)
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to update department: {str(e)}")

    async def delete_department(self, db: AsyncSession, department_id: int) -> bool:
        db_dept = await self._get_department_orm_by_id(db, department_id)
        if not db_dept:
            return False

        try:
            # cannot delete if employees exist
            emp_count = await self._get_employee_count(db, department_id)
            if emp_count > 0:
                raise ValidationError(f"Cannot delete department: {emp_count} employees assigned")

            # cannot delete if children exist
            if db_dept.children:
                raise ValidationError(f"Cannot delete department: {len(db_dept.children)} child departments exist")

            await db.delete(db_dept)
            await db.commit()
            return True
        except IntegrityError as e:
            await db.rollback()
            raise ValidationError(f"Failed to delete department: {str(e)}")

    async def _would_create_circular_reference(
        self, db: AsyncSession, department_id: int, new_parent_id: int
    ) -> bool:
        current_id = new_parent_id
        visited = set()
        while current_id and current_id not in visited:
            visited.add(current_id)
            if current_id == department_id:
                return True
            res = await db.execute(
                select(Department.parent_dept_id).where(Department.department_id == current_id)
            )
            current_id = res.scalar_one_or_none()
        return False

    # ---------- methods missing in your runtime (now added) ----------

    async def get_department_hierarchy(
        self, db: AsyncSession, root_department_id: Optional[int] = None
    ) -> List[DepartmentRead]:
        if root_department_id is not None:
            root = await self._get_department_orm_by_id(db, root_department_id)
            if not root:
                raise NotFoundError(f"Department with ID {root_department_id} not found")
            return [await self._populate_department_read(db, root)]

        stmt = (
            select(Department)
            .where(Department.parent_dept_id.is_(None))
            .options(
                selectinload(Department.parent),
                selectinload(Department.children),
                selectinload(Department.location).selectinload(Location.country),
                selectinload(Department.employees),
            )
            .order_by(Department.dept_name)
        )
        res = await db.execute(stmt)
        tops = list(res.scalars().all())
        return [await self._populate_department_read(db, d) for d in tops]

    async def get_department_employees(
        self, db: AsyncSession, department_id: int
    ) -> List[Employee]:
        stmt = (
            select(Employee)
            .where(Employee.department_id == department_id)
            .options(
                selectinload(Employee.department),
                selectinload(Employee.job),
                selectinload(Employee.manager),
            )
            .order_by(Employee.first_name, Employee.last_name)
        )
        res = await db.execute(stmt)
        return list(res.scalars().all())

    async def assign_department_manager(
        self, db: AsyncSession, department_id: int, employee_id: int
    ) -> Optional[DepartmentRead]:
        dept = await self._get_department_orm_by_id(db, department_id)
        if not dept:
            raise NotFoundError(f"Department with ID {department_id} not found")

        emp_res = await db.execute(select(Employee).where(Employee.employee_id == employee_id))
        emp = emp_res.scalar_one_or_none()
        if not emp:
            raise NotFoundError(f"Employee with ID {employee_id} not found")

        if emp.department_id != department_id:
            raise ValidationError("Employee must be in the same department to be assigned as manager")

        # Simple flag: manager == employee with no manager
        emp.manager_id = None
        await db.commit()
        return await self._populate_department_read(db, dept)


# ---------- pagination helper and provider ----------

def create_pagination_info(
    total_items: int, pagination_params: PaginationParams
) -> PaginationInfo:
    total_pages = (total_items + pagination_params.limit - 1) // pagination_params.limit
    if total_pages == 0 and total_items == 0:
        total_pages = 1
    return PaginationInfo(
        page=pagination_params.page,
        limit=pagination_params.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=pagination_params.page < total_pages,
        has_prev=pagination_params.page > 1 and total_pages > 0,
    )


def get_department_service() -> DepartmentService:
    return DepartmentService()
