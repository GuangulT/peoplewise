from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from src.models.asset import AssetStatusEnum

class AssetBase(BaseModel):
    tag: str = Field(..., max_length=64)
    type: str = Field(..., max_length=50)
    model: Optional[str] = Field(None, max_length=100)
    serial: Optional[str] = Field(None, max_length=100)
    purchase_date: Optional[datetime] = None
    cost: Optional[Decimal] = None
    status: AssetStatusEnum = AssetStatusEnum.in_stock
    notes: Optional[str] = None

class AssetCreate(AssetBase): pass

class AssetUpdate(BaseModel):
    type: Optional[str] = Field(None, max_length=50)
    model: Optional[str] = Field(None, max_length=100)
    serial: Optional[str] = Field(None, max_length=100)
    purchase_date: Optional[datetime] = None
    cost: Optional[Decimal] = None
    status: Optional[AssetStatusEnum] = None
    notes: Optional[str] = None

class AssetRead(AssetBase):
    asset_id: int
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}

class AssetAssignmentBase(BaseModel):
    asset_id: int
    employee_id: int
    condition_notes: Optional[str] = None

class AssetAssignmentCreate(AssetAssignmentBase): pass

class AssetAssignmentUpdate(BaseModel):
    employee_id: Optional[int] = None
    returned_at: Optional[datetime] = None
    condition_notes: Optional[str] = None

class AssetAssignmentRead(AssetAssignmentBase):
    assignment_id: int
    assigned_at: datetime
    returned_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}
