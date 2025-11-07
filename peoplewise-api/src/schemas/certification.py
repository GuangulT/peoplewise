from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from src.models.certification import CertificationStatusEnum

class CertificationBase(BaseModel):
    employee_id: int
    name: str = Field(..., max_length=120)
    issuer: Optional[str] = Field(None, max_length=120)
    license_no: Optional[str] = Field(None, max_length=120)
    issued_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    status: CertificationStatusEnum = CertificationStatusEnum.active

class CertificationCreate(CertificationBase): pass

class CertificationUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=120)
    issuer: Optional[str] = Field(None, max_length=120)
    license_no: Optional[str] = Field(None, max_length=120)
    issued_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    status: Optional[CertificationStatusEnum] = None

class CertificationRead(CertificationBase):
    cert_id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
