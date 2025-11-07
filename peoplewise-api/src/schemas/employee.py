# src/schemas/employee.py
from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict, computed_field

from src.schemas.job_title import JobReadMinimal
from src.schemas.department_minimal import DepartmentReadMinimal  
from src.schemas.job_title import JobReadMinimal
from src.schemas.employee_minimal import ManagerReadMinimal

class EmployeeBase(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    hire_date: Optional[date] = None
    current_salary: Optional[float] = None

    department_id: Optional[int] = None
    job_id: Optional[int] = None
    manager_id: Optional[int] = None


class EmployeeCreate(EmployeeBase):
    ssn: str = Field(..., description="SSN will be stored securely")
    hire_date: date = Field(..., description="Hire date is required")
    department_id: int = Field(..., description="Existing department_id")
    job_id: int = Field(..., description="Existing job_id")
    manager_id: Optional[int] = None


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    ssn: Optional[str] = None
    date_of_birth: Optional[date] = None
    hire_date: Optional[date] = None
    current_salary: Optional[float] = None

    department_id: Optional[int] = None
    job_id: Optional[int] = None
    manager_id: Optional[int] = None




class EmployeeRead(EmployeeBase):
    """
    API read model embedding minimal related objects.
    No forward refs remain, so OpenAPI can build without rebuild hooks.
    """
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    employee_id: int
    ssn: Optional[str] = None

    @computed_field(return_type=int, alias="id")
    def id_(self) -> int:
        return self.employee_id

    department: DepartmentReadMinimal | None = None
    job: Optional[JobReadMinimal] = None
    manager: Optional[ManagerReadMinimal] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

