from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional

class JobBase(BaseModel):
    job_title: str = Field(..., max_length=50)
    job_description: Optional[str] = None
    pay_grade_id: int

class JobCreate(JobBase):
    pass

class JobUpdate(BaseModel):
    job_title: Optional[str] = Field(None, max_length=50)
    job_description: Optional[str] = None
    pay_grade_id: Optional[int] = None

class JobReadMinimal(BaseModel):
    job_id: int
    job_title: str
    model_config = {"from_attributes": True}

class JobRead(JobBase):
    job_id: int
    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [{
                "job_id": 1,
                "job_title": "Software Engineer",
                "job_description": "Develops and maintains software applications",
                "pay_grade_id": 2
            }]
        },
    }
