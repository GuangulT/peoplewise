# src/schemas/employee_minimal.py
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class EmployeeReadMinimal(BaseModel):
    """
    Minimal employee view for embedding in other schemas (e.g., DepartmentRead)
    with no references back to Department or other heavy schemas.
    """
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    employee_id: int = Field(..., alias="id")
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None

class ManagerReadMinimal(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    employee_id: int = Field(..., alias="id")
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
