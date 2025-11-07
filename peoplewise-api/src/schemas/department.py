from __future__ import annotations
from typing import Optional, List
from pydantic import BaseModel, Field

from src.schemas.department_minimal import DepartmentReadMinimal
from src.schemas.employee_minimal import ManagerReadMinimal  # your canonical manager minimal

class DepartmentBase(BaseModel):
    dept_name: str

class DepartmentCreate(DepartmentBase):
    parent_dept_id: Optional[int] = None
    location_id: int

class DepartmentUpdate(BaseModel):
    dept_name: Optional[str] = None
    parent_dept_id: Optional[int] = None
    location_id: Optional[int] = None

class DepartmentRead(DepartmentBase):
    department_id: int
    parent_dept_id: Optional[int] = None
    location_id: int

    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    manager: Optional[ManagerReadMinimal] = None
    parent: Optional[DepartmentReadMinimal] = None
    children: List[DepartmentReadMinimal] = Field(default_factory=list)
    location: Optional["LocationReadMinimal"] = None
    employee_count: int = 0

    model_config = {"from_attributes": True, "populate_by_name": True}

class LocationReadMinimal(BaseModel):
    location_id: int
    city: str
    country: str
    model_config = {"from_attributes": True}
