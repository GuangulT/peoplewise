from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from src.models.work_auth import WorkAuthStatusEnum

class WorkAuthBase(BaseModel):
    employee_id: int
    document_type: str = Field(..., max_length=80)
    document_number: Optional[str] = Field(None, max_length=120)
    country: str = Field(..., min_length=2, max_length=2)
    issued_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    status: WorkAuthStatusEnum = WorkAuthStatusEnum.valid

class WorkAuthCreate(WorkAuthBase): pass

class WorkAuthUpdate(BaseModel):
    document_type: Optional[str] = Field(None, max_length=80)
    document_number: Optional[str] = Field(None, max_length=120)
    country: Optional[str] = Field(None, min_length=2, max_length=2)
    issued_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    status: Optional[WorkAuthStatusEnum] = None

class WorkAuthRead(WorkAuthBase):
    wa_id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
