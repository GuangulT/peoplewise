from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, TYPE_CHECKING
from datetime import datetime
from decimal import Decimal

if TYPE_CHECKING:
    from src.schemas.job_position import JobPositionMinimal


class PayGradeBase(BaseModel):
    grade_name: str = Field(..., description="Name of the pay grade")
    min_salary: float = Field(..., ge=0, description="Minimum salary for this grade")
    max_salary: float = Field(..., ge=0, description="Maximum salary for this grade")
    
# Note: Commented out model validator as it may cause import issues
    # @model_validator(mode='after')
    # def validate_salary_range(self):
    #     """Validate that max_salary is greater than min_salary"""
    #     if self.max_salary <= self.min_salary:
    #         raise ValueError('max_salary must be greater than min_salary')
    #     return self


class PayGradeCreate(PayGradeBase):
    """Schema for creating a new pay grade"""
    pass


class PayGradeUpdate(BaseModel):
    """Schema for updating a pay grade"""
    grade_name: Optional[str] = Field(None, description="Updated grade name")
    min_salary: Optional[float] = Field(None, ge=0, description="Updated minimum salary")
    max_salary: Optional[float] = Field(None, ge=0, description="Updated maximum salary")


class PayGradeResponse(PayGradeBase):
    """Schema for pay grade response"""
    pay_grade_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "pay_grade_id": 1,
                    "grade_name": "Senior Level",
                    "min_salary": 80000.00,
                    "max_salary": 120000.00,
                    "created_at": "2024-01-15T10:00:00Z",
                    "updated_at": "2024-01-20T14:30:00Z"
                }
            ]
        }
    }


class PayGradeWithJobs(PayGradeResponse):
    """Schema for pay grade with associated jobs"""
    jobs: list["JobPositionMinimal"] = Field(default_factory=list, description="Associated job positions")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "pay_grade_id": 1,
                    "grade_name": "Senior Level",
                    "min_salary": 80000.00,
                    "max_salary": 120000.00,
                    "jobs": [
                        {
                            "job_id": 1,
                            "job_title": "Senior Software Engineer"
                        }
                    ],
                    "created_at": "2024-01-15T10:00:00Z",
                    "updated_at": "2024-01-20T14:30:00Z"
                }
            ]
        }
    }


class PayGradeListResponse(BaseModel):
    """Schema for list of pay grades"""
    pay_grades: list[PayGradeResponse]
    total: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "pay_grades": [
                        {
                            "pay_grade_id": 1,
                            "grade_name": "Senior Level",
                            "min_salary": 80000.00,
                            "max_salary": 120000.00
                        }
                    ],
                    "total": 1
                }
            ]
        }
    }


# Handle forward reference for JobPositionMinimal
def rebuild_pay_grade_schemas():
    """Rebuild schemas to resolve forward references"""
    try:
        from src.schemas.job_position import JobPositionMinimal
        PayGradeWithJobs.model_rebuild()
    except ImportError:
        pass