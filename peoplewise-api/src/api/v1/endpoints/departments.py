from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.schemas.department import DepartmentCreate, DepartmentUpdate, DepartmentRead
from src.schemas.base import SuccessResponse
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.employee import EmployeeRead
from src.services.department_service import DepartmentService, get_department_service
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.core.pagination import PaginationParams, get_pagination_params
from src.core.sorting import SortingParams, get_sorting_params
from src.core.filtering import ModelFilterSet
from src.core.exceptions import ValidationError, NotFoundError
from src.models.department import Department as DepartmentModel

router = APIRouter()


async def get_department_filters(request: Request) -> ModelFilterSet:
    return ModelFilterSet(model=DepartmentModel, request=request)


@router.post(
    "/",
    response_model=SuccessResponse[DepartmentRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create New Department",
    description="Creates a new department.",
)
async def create_department_endpoint(
    department_data: DepartmentCreate,
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        created_department = await service.create_department(db=db, department_data=department_data)
        if not created_department:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create department")
        return SuccessResponse[DepartmentRead](data=created_department)
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/hierarchy",
    response_model=SuccessResponse[List[DepartmentRead]],
    summary="Get Department Hierarchy",
    description="Retrieves the full department hierarchy tree or hierarchy starting from a specific department.",
)
async def get_department_hierarchy_endpoint(
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
    root_department_id: Optional[int] = Query(
        None, description="Root department ID to start hierarchy from. If not provided, returns all top-level departments."
    ),
):
    try:
        hierarchy = await service.get_department_hierarchy(db=db, root_department_id=root_department_id)
        return SuccessResponse[List[DepartmentRead]](data=hierarchy)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/",
    response_model=PaginatedResponse[DepartmentRead],
    summary="List Departments",
    description="Retrieves a list of departments with pagination, sorting, and filtering.",
)
async def list_departments_endpoint(
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    sorting: SortingParams = Depends(get_sorting_params),
    filters: ModelFilterSet = Depends(get_department_filters),
    current_user: FastAPIUser = Depends(get_current_active_user),
    parent_id: Optional[int] = Query(
        None,
        description="Filter by parent department ID. Use 0 for top-level departments (parent_id is NULL).",
    ),
):
    departments, pagination_info = await service.list_departments(
        db=db,
        pagination=pagination,
        sorting=sorting,
        filters=filters,
        parent_id_filter=parent_id,
    )
    return PaginatedResponse[DepartmentRead](
        data=PaginatedResponseData(items=departments, pagination=pagination_info)
    )


@router.get(
    "/{department_id}",
    response_model=SuccessResponse[DepartmentRead],
    summary="Get Department by ID",
    description="Retrieves details of a specific department by its ID.",
)
async def get_department_endpoint(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    department = await service.get_department_by_id(db=db, department_id=department_id)
    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return SuccessResponse[DepartmentRead](data=department)


@router.patch(
    "/{department_id}",
    response_model=SuccessResponse[DepartmentRead],
    summary="Update Department",
    description="Updates specified fields for an existing department.",
)
async def update_department_endpoint(
    department_id: int,
    department_data: DepartmentUpdate,
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        updated_department = await service.update_department(
            db=db, department_id=department_id, department_data=department_data
        )
        if updated_department is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found to update")
        return SuccessResponse[DepartmentRead](data=updated_department)
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/{department_id}",
    response_model=SuccessResponse[None],
    summary="Delete Department",
    description="Deletes a department. Consider implications for child departments and employees.",
)
async def delete_department_endpoint(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        success = await service.delete_department(db=db, department_id=department_id)
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found or failed to delete")
        return SuccessResponse[None](message="Department successfully deleted.")
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/{department_id}/employees",
    response_model=SuccessResponse[List[EmployeeRead]],
    summary="Get Department Employees",
    description="Retrieves all employees in a specific department.",
)
async def get_department_employees_endpoint(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        employees = await service.get_department_employees(db=db, department_id=department_id)

        # Build response items with correct field names for EmployeeRead
        items: List[EmployeeRead] = [
            EmployeeRead(
                employee_id=e.employee_id,          # <-- use employee_id (NOT id)
                first_name=e.first_name,
                last_name=e.last_name,
                email=e.email,
                phone=e.phone,
                hire_date=e.hire_date,
                current_salary=getattr(e, "current_salary", None),
                created_at=getattr(e, "created_at", None),
                updated_at=getattr(e, "updated_at", None),
            )
            for e in employees
        ]

        return SuccessResponse[List[EmployeeRead]](data=items)

    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))



@router.post(
    "/{department_id}/assign-manager",
    response_model=SuccessResponse[DepartmentRead],
    summary="Assign Department Manager",
    description="Assigns an employee as the manager of a department.",
)
async def assign_department_manager_endpoint(
    department_id: int,
    employee_id: int = Query(..., description="Employee ID to assign as manager"),
    db: AsyncSession = Depends(get_db),
    service: DepartmentService = Depends(get_department_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        updated_department = await service.assign_department_manager(
            db=db, department_id=department_id, employee_id=employee_id
        )
        return SuccessResponse[DepartmentRead](data=updated_department)
    except NotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
