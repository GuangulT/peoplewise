from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional

from src.schemas.job_title import JobReadMinimal
# ✅ import the dependency-free minimal to avoid circular imports
from src.schemas.department_minimal import DepartmentReadMinimal


class JobPositionBase(BaseModel):
    """Logical view of a job within a department with an optional pay grade label."""
    job_id: int = Field(..., description="FK to job.job_id")
    department_id: Optional[int] = Field(None, description="FK to department.department_id")


class JobPositionCreate(JobPositionBase):
    """Kept for API compatibility; positions are computed so this is a no-op server-side."""
    pass


class JobPositionUpdate(BaseModel):
    """Kept for API compatibility; positions are computed so this is a no-op server-side."""
    job_id: Optional[int] = None
    department_id: Optional[int] = None


class JobPositionMinimal(BaseModel):
    """Compact representation for nesting."""
    job: JobReadMinimal
    department: Optional[DepartmentReadMinimal] = None
    model_config = {"from_attributes": True}


class JobPositionResponse(BaseModel):
    """Full read shape returned by the service."""
    job: JobReadMinimal
    department: Optional[DepartmentReadMinimal] = None
    pay_grade_name: Optional[str] = None
    headcount: int = 0
    model_config = {"from_attributes": True}
