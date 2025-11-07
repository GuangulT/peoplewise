# src/api/v1/endpoints/employees.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from src.core.deps import get_current_active_user
from src.core.filtering import ModelFilterSet
from src.core.pagination import PaginationParams, get_pagination_params
from src.core.sorting import SortingParams, get_sorting_params
from src.db.database import get_db
from src.models.employee import Employee as EmployeeModel
from src.models.fastapi_user import FastAPIUser
from src.schemas.base import SuccessResponse
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeRead
from src.services.employee_service import EmployeeService, get_employee_service
from src.models.employee import Employee

router = APIRouter(prefix="/employees", tags=["Employees V1"])


# Build a filter set from the incoming request for dynamic filtering
async def get_employee_filters(request: Request) -> ModelFilterSet:
    return ModelFilterSet(model=EmployeeModel, request=request)


@router.post(
    "/",
    response_model=SuccessResponse[EmployeeRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create New Employee",
    description="Creates a new employee record.",
)
async def create_employee_endpoint(
    employee_data: EmployeeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    try:
        db_employee = await service.create_employee(db=db, employee_data=employee_data)
        if not db_employee:
            raise HTTPException(status_code=500, detail="Failed to create employee")
        return SuccessResponse[EmployeeRead](data=EmployeeRead.model_validate(db_employee))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/search",
    response_model=PaginatedResponse[EmployeeRead],
    summary="Search Employees",
    description="Search employees by name, email, department, or job title.",
)
async def search_employees_endpoint(
    q: str = Query(..., description="Search term"),
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    pagination: PaginationParams = Depends(get_pagination_params),
    service: EmployeeService = Depends(get_employee_service),
):
    employees, pagination_info = await service.search_employees(
        db=db, search_term=q, pagination=pagination
    )
    employee_reads = [EmployeeRead.model_validate(emp) for emp in employees]
    return PaginatedResponse[EmployeeRead](
        data=PaginatedResponseData(items=employee_reads, pagination=pagination_info)
    )


@router.get(
    "/{employee_id}",
    response_model=SuccessResponse[EmployeeRead],
    summary="Get Employee by ID",
)
async def get_employee_endpoint(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    db_employee = await service.get_employee_by_id(db=db, employee_id=employee_id)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return SuccessResponse[EmployeeRead](data=EmployeeRead.model_validate(db_employee))


@router.get(
    "/",
    response_model=PaginatedResponse[EmployeeRead],
    summary="List Employees",
    description="Supports pagination, sorting, and filtering via query params.",
)
async def list_employees_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    pagination: PaginationParams = Depends(get_pagination_params),
    sorting: SortingParams = Depends(get_sorting_params),
    filters: ModelFilterSet = Depends(get_employee_filters),
    service: EmployeeService = Depends(get_employee_service),
):
    employees, pagination_info = await service.list_employees(
        db=db, pagination=pagination, sorting=sorting, filters=filters
    )
    employee_reads = [EmployeeRead.model_validate(emp) for emp in employees]
    return PaginatedResponse[EmployeeRead](
        data=PaginatedResponseData(items=employee_reads, pagination=pagination_info)
    )


@router.patch(
    "/{employee_id}",
    response_model=SuccessResponse[EmployeeRead],
    summary="Update Employee",
)
async def update_employee_endpoint(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    try:
        updated = await service.update_employee(db=db, employee_id=employee_id, payload=employee_data)
        if updated is None:
            raise HTTPException(status_code=404, detail="Employee not found to update")
        return SuccessResponse[EmployeeRead](data=EmployeeRead.model_validate(updated))
    except ValueError as e:
        msg = str(e)
        if "does not exist" in msg and "Employee with ID" in msg:
            raise HTTPException(status_code=404, detail=msg)
        raise HTTPException(status_code=400, detail=msg)


@router.delete(
    "/{employee_id}",
    response_model=SuccessResponse[None],
    summary="Delete Employee",
    description="Currently performs a hard delete (no soft-delete fields in DB).",
)
async def delete_employee_endpoint(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),  # kept for signature stability
):
    # Fast existence check without loading relationships
    exists = await db.execute(
        select(Employee.employee_id).where(Employee.employee_id == employee_id)
    )
    if exists.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Employee not found to delete")

    # Bulk delete avoids ORM relationship access entirely
    result = await db.execute(
        delete(Employee).where(Employee.employee_id == employee_id)
    )
    await db.commit()

    # Guard for rare races where the row vanished after the existence check
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Employee not found to delete")

    return SuccessResponse[None](message="Employee deleted.")


@router.get(
    "/{employee_id}/hierarchy",
    response_model=SuccessResponse[EmployeeRead],
    summary="Get Employee Hierarchy",
)
async def get_employee_hierarchy_endpoint(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    db_employee = await service.get_employee_hierarchy(db=db, employee_id=employee_id)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return SuccessResponse[EmployeeRead](data=EmployeeRead.model_validate(db_employee))


@router.get(
    "/{manager_id}/reports",
    response_model=SuccessResponse[List[EmployeeRead]],
    summary="Get Direct Reports",
)
async def get_direct_reports_endpoint(
    manager_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    reports = await service.get_direct_reports(db=db, manager_id=manager_id)
    employee_reads = [EmployeeRead.model_validate(emp) for emp in reports]
    return SuccessResponse[List[EmployeeRead]](data=employee_reads)


@router.get(
    "/department/{department_id}",
    response_model=PaginatedResponse[EmployeeRead],
    summary="Get Employees by Department",
)
async def get_employees_by_department_endpoint(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    pagination: PaginationParams = Depends(get_pagination_params),
    service: EmployeeService = Depends(get_employee_service),
):
    employees, pagination_info = await service.get_employees_by_department(
        db=db, department_id=department_id, pagination=pagination
    )
    employee_reads = [EmployeeRead.model_validate(emp) for emp in employees]
    return PaginatedResponse[EmployeeRead](
        data=PaginatedResponseData(items=employee_reads, pagination=pagination_info)
    )


@router.get(
    "/email/{email}",
    response_model=SuccessResponse[EmployeeRead],
    summary="Get Employee by Email",
)
async def get_employee_by_email_endpoint(
    email: str,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: EmployeeService = Depends(get_employee_service),
):
    emp = await service.get_employee_by_email(db=db, email=email)
    if emp is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return SuccessResponse[EmployeeRead](data=EmployeeRead.model_validate(emp))
