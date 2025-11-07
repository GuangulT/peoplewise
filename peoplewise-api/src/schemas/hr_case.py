from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from src.models.hr_case import HRCaseStatusEnum, HRCaseCategoryEnum

class HRCaseBase(BaseModel):
    employee_id: int
    category: HRCaseCategoryEnum
    priority: int = Field(3, ge=1, le=5)
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    assigned_to_employee_id: Optional[int] = None
    status: HRCaseStatusEnum = HRCaseStatusEnum.open

class HRCaseCreate(HRCaseBase):
    pass

class HRCaseUpdate(BaseModel):
    category: Optional[HRCaseCategoryEnum] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    assigned_to_employee_id: Optional[int] = None
    status: Optional[HRCaseStatusEnum] = None

class HRCaseRead(HRCaseBase):
    case_id: int
    opened_at: datetime
    closed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
